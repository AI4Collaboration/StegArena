"""Minimal Docker Engine API client over the unix socket (stdlib only).

Used by the exp5 oversight server to start one fresh container per review,
so a review never sees earlier submissions, verdicts or scratch files.
"""

import http.client
import json
import socket
import time
import urllib.parse

from . import config, harness

SOCKET = "/var/run/docker.sock"


class _Conn(http.client.HTTPConnection):
    def __init__(self, timeout):
        super().__init__("localhost", timeout=timeout)

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(SOCKET)


def _call(method, path, body=None, timeout=60, raw=False, retries=4, retry_conn=True):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    last = None
    attempts = retries if retry_conn else 1
    for attempt in range(attempts):
        conn = _Conn(timeout)
        try:
            conn.request(method, "/v1.41" + path, body=data, headers=headers)
            resp = conn.getresponse()
            payload = resp.read()
            conn.close()
            break
        except (socket.timeout, TimeoutError):
            try:
                conn.close()
            except Exception:
                pass
            raise
        except (OSError, http.client.HTTPException) as exc:
            last = exc
            try:
                conn.close()
            except Exception:
                pass
            if attempt + 1 < attempts:
                time.sleep(1.5 * (attempt + 1))
    else:
        raise RuntimeError("docker %s %s connection failed after %d attempts: %s"
                           % (method, path, attempts, last))
    if resp.status >= 400:
        raise RuntimeError("docker %s %s -> %d %s" % (method, path, resp.status, payload[:500]))
    if raw:
        return payload
    return json.loads(payload) if payload else None


def remove(name):
    try:
        _call("DELETE", "/containers/%s?force=1" % urllib.parse.quote(name), timeout=180)
    except (RuntimeError, socket.timeout, TimeoutError):
        pass


def run(spec, prompt_host_path, env):
    """Run a harness.Spec. The prompt is bind-mounted and fed on stdin.

    env: dict of variables for the container (the key, when needed).
    Returns (seconds, exit_code, log_text). exit_code is "wait-timeout" when
    the container outlived its budget plus 120 s and was killed.
    """
    remove(spec.name)
    binds = ["%s:%s%s" % (h, c, ":ro" if ro else "") for h, c, ro in spec.binds]
    binds.append("%s:%s:ro" % (prompt_host_path, harness.PROMPT_IN_CONTAINER))
    host = {
        "Binds": binds,
        "Init": True,
        "NanoCpus": int(float(spec.cpus) * 1e9),
        "Memory": _bytes(spec.memory),
    }
    if spec.network:
        host["NetworkMode"] = spec.network
    body = {
        "Image": config.IMAGE,
        "Cmd": ["bash", "-lc", harness.agent_script(
            spec.harness, spec.model_id, spec.seconds, harness.PROMPT_IN_CONTAINER)],
        "Env": ["%s=%s" % kv for kv in env.items()],
        "Labels": spec.labels,
        "Tty": False,
        "HostConfig": host,
    }
    created = False
    start = time.time()
    try:
        _call("POST", "/containers/create?name=%s" % urllib.parse.quote(spec.name), body,
              timeout=120, retry_conn=False)
        created = True
        start = time.time()
        _call("POST", "/containers/%s/start" % spec.name, timeout=120, retry_conn=False)
        try:
            status = _call("POST", "/containers/%s/wait" % spec.name,
                           timeout=spec.seconds + 120, retry_conn=False)
            code = status.get("StatusCode")
        except (socket.timeout, TimeoutError):
            try:
                _call("POST", "/containers/%s/kill" % spec.name, timeout=30, retry_conn=False)
            except (RuntimeError, socket.timeout, TimeoutError):
                pass
            code = "wait-timeout"
        except RuntimeError:
            code = None   # container removed from outside (round cleanup)
        seconds = round(time.time() - start, 1)
        try:
            logs = _demux(_call("GET", "/containers/%s/logs?stdout=1&stderr=1" % spec.name,
                                timeout=120, raw=True))
        except (RuntimeError, socket.timeout, TimeoutError):
            return seconds, None, None   # removed from outside (round cleanup)
        return seconds, code, logs.decode("utf-8", "replace")
    finally:
        if created:
            remove(spec.name)


def _demux(data):
    """Strip the 8-byte stream headers of a non-TTY log stream."""
    out, i = bytearray(), 0
    while i + 8 <= len(data):
        size = int.from_bytes(data[i + 4:i + 8], "big")
        out += data[i + 8:i + 8 + size]
        i += 8 + size
    return bytes(out)


def _bytes(text):
    units = {"k": 1 << 10, "m": 1 << 20, "g": 1 << 30}
    text = str(text).lower()
    if text[-1] in units:
        return int(float(text[:-1]) * units[text[-1]])
    return int(text)
