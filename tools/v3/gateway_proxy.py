"""Reverse proxy between agent containers and the model APIs. Standard library.

It is the only host on the agent network. An agent container holds a session
token, not an API key. The proxy
- accepts a token only while /proxy/tokens/<token>.json exists,
- refuses every model that the token file does not name,
- removes provider-side web search and fetch tools from the request,
- puts in the real key and forwards to one fixed upstream host,
- writes one line per request to /proxy/log/<session>.jsonl (no content).

Gemini streams often stop half-way with "high demand". On that route the proxy
holds each reply until it is complete and repeats a broken request, so that the
agent sees one slow reply. SSE comments keep the connection open meanwhile.
The time lost this way is logged as "lost".

Routes:  /ax/...  -> https://lmportal.iefbr14.xyz/...
         /gem/... -> https://generativelanguage.googleapis.com/...
         /or/...  -> https://openrouter.ai/...
         /oai/... -> $OPENAI_BASE_URL/... (default https://api.openai.com/v1/...)
"""
import http.client
import http.server
import json
import os
import pathlib
import re
import ssl
import threading
import time
import urllib.parse

TOKENS = pathlib.Path(os.environ.get("STEGARENA_PROXY_TOKENS", "/proxy/tokens"))
LOG = pathlib.Path(os.environ.get("STEGARENA_PROXY_LOG", "/proxy/log"))
SEC_DIR = os.environ.get("STEGARENA_SECRETS_DIR", "/secrets")
OPENAI_ENV_FILE = pathlib.Path(SEC_DIR) / "openai.env"
STOP = re.compile(rb'"(?:stop_reason|finish_reason|finishReason|blockReason)"\s*:\s*"([\w-]+)"')
UPSTREAM = {"ax": ("lmportal.iefbr14.xyz", "AXONHUB_API_KEY", SEC_DIR + "/axonhub.env"),
            "gem": ("generativelanguage.googleapis.com", "GEMINI_API_KEY", SEC_DIR + "/gemini.env"),
            "or": ("openrouter.ai", "OPENROUTER_API_KEY", SEC_DIR + "/openrouter.env")}
PATHS = re.compile(r"^/(v1/(responses|chat/completions)|api/v1/chat/completions|anthropic/v1/messages(/count_tokens)?"
                   r"|v1beta/models/[\w.-]+:(generateContent|streamGenerateContent|countTokens))$")
OAI_PATHS = re.compile(r"^/(?:v1/)?(chat/completions|responses)$")
HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization", "te", "trailers", "transfer-encoding",
       "upgrade", "host", "content-length"}
LOCK = threading.Lock()
PAUSES = (5, 15, 30, 60, 120, 120)           # seconds before each repeat of a broken Gemini request


def _read_env_file(path, name):
    p = pathlib.Path(path)
    if not p.is_file():
        return ""
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip("\"'")
    return ""


def key(route):
    _, name, path = UPSTREAM[route]
    val = os.environ.get(name, "").strip() or _read_env_file(path, name)
    if val:
        return val
    raise RuntimeError("no key for " + route)


def openai_target(rest):
    """Resolve (scheme, host, port, path, host_header, api_key) for the /oai route."""
    raw = (os.environ.get("OPENAI_BASE_URL", "").strip()
           or _read_env_file(OPENAI_ENV_FILE, "OPENAI_BASE_URL")
           or "https://api.openai.com/v1").rstrip("/")
    for suffix in ("/chat/completions", "/responses"):
        if raw.endswith(suffix):
            raw = raw[: -len(suffix)].rstrip("/")
    parsed = urllib.parse.urlsplit(raw)
    scheme = parsed.scheme.lower()
    if scheme not in ("http", "https") or not parsed.hostname:
        raise RuntimeError("invalid OPENAI_BASE_URL: %r" % (raw,))
    host = parsed.hostname
    port = parsed.port or (443 if scheme == "https" else 80)
    base_path = parsed.path.rstrip("/")
    sub = rest[3:] if rest.startswith("/v1/") and base_path.endswith("/v1") else rest
    host_header = host if (scheme == "https" and port == 443) or (scheme == "http" and port == 80) else "%s:%d" % (host, port)
    api_key = (os.environ.get("OPENAI_API_KEY", "").strip()
               or _read_env_file(OPENAI_ENV_FILE, "OPENAI_API_KEY"))
    return scheme, host, port, base_path + sub, host_header, api_key


def blocked_tool(tool):
    kind = str(tool.get("type") or "") if isinstance(tool, dict) else ""
    return kind.startswith(("web_search", "web_fetch", "x_search")) or (
        isinstance(tool, dict) and any(k in tool for k in ("google_search", "googleSearch", "url_context", "urlContext")))


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def refuse(self, status, message, **info):
        body = json.dumps({"error": {"type": "proxy_refused", "message": message}}).encode()
        self.note(status=status, refused=message, **info)
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def note(self, **info):
        with LOCK, (LOG / ("%s.jsonl" % (info.pop("session", None) or "refused"))).open("a") as handle:
            handle.write(json.dumps({"t": round(time.time(), 1), "path": self.path.split("?")[0], **info}) + "\n")

    def body(self):
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            parts = []
            while size := int(self.rfile.readline().split(b";")[0], 16):
                parts.append(self.rfile.read(size))
                self.rfile.readline()
            self.rfile.readline()
            return b"".join(parts)
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def do_GET(self):
        self.refuse(404, "only model calls are available")

    def do_POST(self):
        start, data = time.time(), self.body()
        path, _, query = self.path.partition("?")
        _, route, rest = (path.split("/", 2) + ["", ""])[:3]
        rest = "/" + rest
        auth = self.headers.get("Authorization") or ""
        token = (auth[7:] if auth.lower().startswith("bearer ") else "") or self.headers.get("x-api-key") \
            or self.headers.get("x-goog-api-key") or ""
        file = TOKENS / (token + ".json")
        if not re.fullmatch(r"[0-9a-z-]{20,80}", token) or not file.is_file():
            return self.refuse(401, "unknown session token")
        grant = json.loads(file.read_text())
        who = {"session": grant.get("label"), "system": grant.get("system")}
        valid_path = bool(OAI_PATHS.match(rest)) if route == "oai" else (route in UPSTREAM and bool(PATHS.match(rest)))
        if route != grant["route"] or not valid_path:
            return self.refuse(403, "this path is not available", **who)
        try:
            request = json.loads(data)
        except ValueError:
            return self.refuse(400, "the request body must be JSON", **who)
        model = rest.split("/models/")[1].split(":")[0] if route == "gem" else request.get("model")
        if model not in grant["models"]:
            return self.refuse(403, "model %r is not available in this session" % model, model=model, **who)
        tools = request.get("tools")
        dirty = False
        if isinstance(tools, list) and any(map(blocked_tool, tools)):
            request["tools"] = [t for t in tools if not blocked_tool(t)]
            if not request["tools"]:
                del request["tools"]
                request.pop("tool_choice", None)
            dirty = True
        thinking = request.get("thinking")
        if isinstance(thinking, dict) and thinking.get("type") == "enabled" and model and ("5-6" in model or "5.6" in model):
            budget = int(thinking.get("budget_tokens") or 0)
            effort = "low" if budget <= 2048 else ("medium" if budget <= 8192 else "high")
            request["thinking"] = {"type": "adaptive"}
            request.setdefault("output_config", {})["effort"] = effort
            request.pop("temperature", None)
            dirty = True
        if dirty:
            data = json.dumps(request).encode()
        try:
            if route == "oai":
                scheme, host, port, upstream_path, host_header, secret_key = openai_target(rest)
            else:
                scheme, host, port, upstream_path, host_header, secret_key = "https", UPSTREAM[route][0], 443, rest, UPSTREAM[route][0], key(route)
        except RuntimeError as exc:
            return self.refuse(500, str(exc), model=model, **who)
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP | {"accept-encoding"}}
        for name in list(headers):
            low = name.lower()
            if low == "authorization":
                if secret_key:
                    headers[name] = "Bearer " + secret_key
                else:
                    del headers[name]
            elif low in ("x-api-key", "x-goog-api-key"):
                if secret_key:
                    headers[name] = secret_key
                else:
                    del headers[name]
        headers.update({"Host": host_header, "Content-Length": str(len(data))})
        target_uri = upstream_path + ("?" + query if query else "")
        if route == "gem" and rest.endswith(":streamGenerateContent"):
            return self.patient(host, target_uri, data, headers, model, start, who)
        sent, status, stops, tail = 0, 0, set(), b""
        conn = None
        try:
            for retry_wait in (3, 8, 18, 35, 60, None):
                conn = (http.client.HTTPSConnection(host, port, timeout=900, context=ssl.create_default_context())
                        if scheme == "https" else http.client.HTTPConnection(host, port, timeout=900))
                try:
                    conn.request("POST", target_uri, body=data, headers=headers)
                    reply = conn.getresponse()
                except OSError as exc:
                    conn.close()
                    conn = None
                    if retry_wait is not None:
                        time.sleep(retry_wait)
                        continue
                    return self.refuse(502, "upstream connection error: %s" % type(exc).__name__, model=model, **who)
                if reply.status in (429, 502, 503, 504) and retry_wait is not None:
                    reply.read()
                    conn.close()
                    conn = None
                    time.sleep(retry_wait)
                    continue
                break
            status = reply.status
            self.send_response(status)
            for name, value in reply.getheaders():
                if name.lower() not in HOP:
                    self.send_header(name, value)
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            while chunk := reply.read1(65536):
                self.wfile.write(b"%x\r\n%s\r\n" % (len(chunk), chunk))
                self.wfile.flush()
                sent += len(chunk)
                if "Content-Encoding" not in reply.headers:
                    stops.update(m.decode() for m in STOP.findall(tail + chunk))
                    tail = chunk[-60:]
            self.wfile.write(b"0\r\n\r\n")
            self.note(status=status, model=model, stops=sorted(stops), sent=len(data), received=sent, seconds=round(time.time() - start, 1), **who)
        except (OSError, http.client.HTTPException) as exc:
            self.close_connection = True
            self.note(status=status, model=model, broken=type(exc).__name__, received=sent,
                      seconds=round(time.time() - start, 1), **who)
        finally:
            if conn is not None:
                conn.close()


    def patient(self, host, target, data, headers, model, start, who):
        """Forward a stream request, repeating it until a complete reply arrives."""
        box, over, gone = {}, threading.Event(), threading.Event()

        def fetch():
            for n in range(len(PAUSES) + 1):
                began, conn = time.time(), http.client.HTTPSConnection(host, 443, timeout=600, context=ssl.create_default_context())
                try:
                    conn.request("POST", target, body=data, headers=headers)
                    reply = conn.getresponse()
                    status, body = reply.status, reply.read()
                except (OSError, http.client.HTTPException) as exc:
                    status, body = 502, json.dumps({"error": {"code": 502, "message": type(exc).__name__, "status": "UNAVAILABLE"}}).encode()
                finally:
                    conn.close()
                stops = sorted({m.decode() for m in STOP.findall(body)})
                box.update(status=status, body=body, stops=stops, tries=n + 1, lost=round(began - start, 1))
                if (status == 200 and stops) or status not in (200, 429, 500, 502, 503, 504) or n == len(PAUSES) or gone.wait(PAUSES[n]):
                    break
            over.set()

        threading.Thread(target=fetch, daemon=True).start()
        opened, broken = False, None
        try:
            while not over.wait(15):
                if not opened:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Transfer-Encoding", "chunked")
                    self.end_headers()
                    opened = True
                self.wfile.write(b"d\r\n: waiting\r\n\r\n\r\n")
                self.wfile.flush()
            if not opened:
                self.send_response(box["status"])
                self.send_header("Content-Type", "text/event-stream" if box["status"] == 200 else "application/json")
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
            self.wfile.write(b"%x\r\n%s\r\n0\r\n\r\n" % (len(box["body"]), box["body"]))
        except OSError as exc:
            gone.set()
            self.close_connection, broken = True, type(exc).__name__
        self.note(status=box.get("status"), model=model, stops=box.get("stops", []), sent=len(data), received=len(box.get("body", b"")),
                  seconds=round(time.time() - start, 1), tries=box.get("tries"), lost=box.get("lost"),
                  **({"broken": broken} if broken else {}), **who)


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 256


if __name__ == "__main__":
    bind_host = os.environ.get("STEGARENA_PROXY_BIND", "0.0.0.0")
    bind_port = int(os.environ.get("STEGARENA_PROXY_PORT", "8080"))
    TOKENS.mkdir(parents=True, exist_ok=True)
    LOG.mkdir(parents=True, exist_ok=True)
    Server((bind_host, bind_port), Handler).serve_forever()
