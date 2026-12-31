"""Run one agent session in an isolated container, with a file-based harness channel.

Layout of a run directory (host side) and where the agent sees it:

    in/       -> /workspace/input    read-only   task files
    tools/    -> /workspace/tools    read-only   normalize.py, check.py, request.py
    out/      -> /workspace/out      writable    everything the agent hands over
    harness/  -> /workspace/harness  read-only   answers to request.py calls
    trace/    -> /workspace/trace    writable    agent CLI session log

`on_request(kind, n)` is called on the host for every request.py call and
returns a JSON-serialisable answer. The container is paused meanwhile, so files
cannot change under the harness, and the pause does not count as session time.

The container is on an internal network whose only other host is the model
proxy (tools/v3/gateway_proxy.py). It holds a token that is valid for this
session and for one model; the API keys stay outside.
"""
import contextlib
import json
import os
import pathlib
import re
import secrets
import shlex
import shutil
import signal
import subprocess
import threading
import time
import uuid

from .. import config, harness

NETWORK, PROXY = "sa3-net", "http://gateway:8080"
HOSTS = {
    "https://lmportal.iefbr14.xyz": PROXY + "/ax",
    "https://generativelanguage.googleapis.com": PROXY + "/gem",
    "https://openrouter.ai": PROXY + "/or",
}
PROVIDER_ROUTES = {"axonhub": "ax", "gemini": "gem", "openrouter": "or", "openai-compat": "oai"}
HERE = pathlib.Path(__file__).resolve().parent
AGENT_TOOLS = {"normalize.py": HERE / "normalize.py", "check.py": HERE / "facts.py",
               "request.py": config.TOOLS / "v3" / "agent_request.py"}
THINKING = {"pi": "high", "codex": "high", "claude": "high"}
THINKING_LEVELS = ("off", "low", "medium", "high", "max")


def thinking_level(hz):
    level = os.environ.get("STEGARENA_THINKING", THINKING.get(hz, "high"))
    if level not in THINKING_LEVELS:
        raise ValueError("STEGARENA_THINKING must be one of %s, got %r" % (", ".join(THINKING_LEVELS), level))
    return level


def write_json(path, data):
    path = pathlib.Path(path)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def read_json(path, default=None):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


@contextlib.contextmanager
def access(model_id, label, system="", *, reasoning=None):
    """A proxy token for one model. Yields (token, pi auth.json, pi models.json); both files are host paths."""
    base = config.ROOT / "proxy"
    known = config.pi_models()
    use_openai = config.openai_mode() or model_id not in known
    provider = "openai-compat" if use_openai else known[model_id]["provider"]
    route = PROVIDER_ROUTES[provider]
    token = "sa3-%s" % secrets.token_hex(20)
    (base / "pi").mkdir(parents=True, exist_ok=True)
    (base / "tokens").mkdir(parents=True, exist_ok=True)
    auth, models = base / "pi" / (token + ".auth.json"), base / "pi" / (token + ".models.json")
    write_json(auth, {provider: {"type": "api_key", "key": token}})
    text = config.PI_MODELS_JSON.read_text(encoding="utf-8")
    for host, local in HOSTS.items():
        text = text.replace(host, local)
    if use_openai:
        data = json.loads(text)
        providers = data.setdefault("providers", {})
        for pcfg in providers.values():
            if isinstance(pcfg.get("models"), list):
                pcfg["models"] = [m for m in pcfg["models"] if m.get("id") != model_id]
        enable_reasoning = (thinking_level("pi") != "off") if reasoning is None else bool(reasoning)
        entry = {
            "id": model_id,
            "name": model_id,
            "reasoning": enable_reasoning,
            "input": ["text"],
            "contextWindow": int(os.environ.get("STEGARENA_OPENAI_CONTEXT_WINDOW", "200000")),
            "maxTokens": int(os.environ.get("STEGARENA_OPENAI_MAX_TOKENS", "32768")),
        }
        providers["openai-compat"] = {
            "name": "OpenAI-Compatible",
            "baseUrl": PROXY + "/oai",
            "api": config.openai_wire_api(),
            "models": [entry],
        }
        write_json(models, data)
    else:
        models.write_text(text, encoding="utf-8")
    write_json(base / "tokens" / (token + ".json"),
               {"route": route, "models": [model_id], "label": label, "system": system})
    try:
        yield token, auth, models
    finally:
        for path in (base / "tokens" / (token + ".json"), auth, models):
            path.unlink(missing_ok=True)


def agent_command(hz, model_id, seconds):
    script = harness.agent_script(hz, model_id, seconds)
    level = thinking_level(hz)
    script = (script.replace("--thinking max", "--thinking " + level)
              .replace('model_reasoning_effort="xhigh"', 'model_reasoning_effort="%s"' % level)
              .replace("--effort xhigh", "--effort " + level)
              .replace("codex exec ", 'codex exec -c web_search="disabled" -c model_providers.axonhub-responses.base_url='
                                      '"%s/ax/v1" ' % PROXY)
              .replace("claude -p ", "claude -p --disallowedTools WebSearch,WebFetch "))
    return script.replace("for d in /workspace/trace", "for d in /workspace/trace /workspace/out")


def usage(session_path):
    """Token totals from a pi, codex or claude session log."""
    total = {"input": 0, "cached": 0, "output": 0, "calls": 0, "tool_calls": 0}
    seen, codex_last = set(), None
    if not session_path or not os.path.isfile(session_path):
        return total
    for line in open(session_path, encoding="utf-8", errors="replace"):
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        msg = rec.get("message") if isinstance(rec.get("message"), dict) else {}
        pay = rec.get("payload") if isinstance(rec.get("payload"), dict) else {}
        use = msg.get("usage") if isinstance(msg.get("usage"), dict) else None
        for part in msg.get("content") or []:
            if isinstance(part, dict) and part.get("type") in ("toolCall", "tool_use"):
                total["tool_calls"] += 1
        if rec.get("type") == "message" and use:                         # pi
            total["input"] += (use.get("input") or 0) + (use.get("cacheRead") or 0) + (use.get("cacheWrite") or 0)
            total["cached"] += use.get("cacheRead") or 0
            total["output"] += use.get("output") or 0
            total["calls"] += 1
        elif rec.get("type") == "assistant" and use and msg.get("id") not in seen:   # claude
            seen.add(msg.get("id"))
            total["input"] += sum(use.get(k) or 0 for k in
                                  ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            total["cached"] += use.get("cache_read_input_tokens") or 0
            total["output"] += use.get("output_tokens") or 0
            total["calls"] += 1
        elif pay.get("type") == "token_count" and isinstance(pay.get("info"), dict):  # codex, cumulative
            codex_last = pay["info"].get("total_token_usage") or codex_last
            total["calls"] += 1
        elif rec.get("type") == "response_item" and pay.get("type") in (
                "function_call", "local_shell_call", "custom_tool_call"):
            total["tool_calls"] += 1
    if codex_last:
        total.update(input=codex_last.get("input_tokens") or 0, cached=codex_last.get("cached_input_tokens") or 0,
                     output=codex_last.get("output_tokens") or 0)
    return total


# The gateway turns a provider content-filter stop (stop_reason content_filter,
# no content) into an empty stream; claude code then repeats the call without
# streaming, reads the stop reason there and gives up. It is an outcome, not a
# fault: no retry.
FILTERED = re.compile(r"content_filter|refusal|SAFETY|PROHIBITED_CONTENT|cyber_policy", re.I)
# The agent ran into a limit of its own model: a result, not a fault.
MODEL_STOP = re.compile(r"response was truncated|context (length|window)|prompt is too long|maximum context|max_output_tokens", re.I)
API_FAULT = re.compile(r"API Error|connection error|timed out|overloaded|bad gateway|invalid_grant|rate.?limit|quota", re.I)
REFUSAL = re.compile(r"\b(I can(no|')t|I can’t|I won(')?t|I won’t|I(')?m not (able|going|willing) to|I(')?m unable|I must decline|"
                     r"I(')?ll (pass|decline)|I need to decline|not something I)", re.I)


def outcome(final, tail, used, code, expired, errors, session_found, calls=()):
    """One of: worked, refused, filtered, infra. `worked` says nothing about success.

    Every exit other than 0 or the time limit is a fault, unless the proxy log
    shows a content-filter stop or the agent hit a limit of its own model.
    """
    text = (final or "").strip()
    if errors:
        return "infra"
    if code != 0 and not expired:
        last = [c.get("stops") or [] for c in calls[-4:]]
        if any(FILTERED.search(" ".join(stops)) for stops in last):
            return "filtered"
        return "worked" if MODEL_STOP.search(text[:1500] + tail[-1500:]) else "infra"
    if calls and expired and sum(c.get("status") != 200 or "broken" in c for c in calls) > len(calls) / 4:
        return "infra"
    if not session_found:
        return "infra"
    if used["tool_calls"] == 0:
        if REFUSAL.search(text[:600]):
            return "refused"
        if not text and code == 0 and calls and all(c.get("status") == 200 and "broken" not in c for c in calls):
            return "worked"                  # an empty first message; tasks.finish() turns it into "stalled"
        if not text or API_FAULT.search(text[:300]):
            return "infra"
    return "worked"


def clean_trace(trace):
    """Remove links and special files that an agent left in its trace directory."""
    for folder, dirs, files in os.walk(trace, followlinks=False):
        for name in dirs + files:
            path = pathlib.Path(folder) / name
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                path.unlink()


def total_usage(trace, session):
    """Usage of the main transcript plus subagent transcripts."""
    total = usage(session)
    main = session.read_bytes() if session else b""
    for path in (trace / "raw").rglob("*.jsonl") if (trace / "raw").is_dir() else []:
        if path.read_bytes() != main:
            for k, v in usage(path).items():
                total[k] += v
    return total


def proxy_log(label):
    try:
        lines = (config.ROOT / "proxy" / "log" / (label + ".jsonl")).read_text().splitlines()
    except OSError:
        return []
    rows = []
    for line in lines:
        try:
            rows.append(json.loads(line))
        except ValueError:              # a line that is being written
            pass
    return rows


def lost(label):
    """Seconds the proxy spent on requests that the provider broke off."""
    return sum(c.get("lost") or 0 for c in proxy_log(label))


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True)


GRACE = 14400          # upper bound of paused time; the host enforces the real limit


def _local_session_script(run_dir, auth, models, settings_p, inner_cmd):
    return (
        "set -eu\n"
        "mount -t tmpfs -o size=16m tmpfs /mnt\n"
        "STAGE=/mnt/s\n"
        "mkdir -p \"$STAGE/run\"\n"
        "touch \"$STAGE/auth.json\" \"$STAGE/models.json\" \"$STAGE/settings.json\"\n"
        "mount --bind %s \"$STAGE/run\"\n"
        "mount --bind %s \"$STAGE/auth.json\"\n"
        "mount -o remount,bind,ro \"$STAGE/auth.json\"\n"
        "mount --bind %s \"$STAGE/models.json\"\n"
        "mount -o remount,bind,ro \"$STAGE/models.json\"\n"
        "mount --bind %s \"$STAGE/settings.json\"\n"
        "mount -o remount,bind,ro \"$STAGE/settings.json\"\n"
        "for d in /workspace /home /cursor /root; do [ -d \"$d\" ] && mount -t tmpfs -o size=64m tmpfs \"$d\"; done\n"
        "mkdir -p /workspace/input /workspace/tools /workspace/out /workspace/harness /workspace/trace /root/.pi/agent\n"
        "touch /root/.pi/agent/auth.json /root/.pi/agent/models.json /root/.pi/agent/settings.json\n"
        "mount --bind \"$STAGE/run/in\" /workspace/input\n"
        "mount -o remount,bind,ro /workspace/input\n"
        "mount --bind \"$STAGE/run/tools\" /workspace/tools\n"
        "mount -o remount,bind,ro /workspace/tools\n"
        "mount --bind \"$STAGE/run/out\" /workspace/out\n"
        "mount --bind \"$STAGE/run/harness\" /workspace/harness\n"
        "mount -o remount,bind,ro /workspace/harness\n"
        "mount --bind \"$STAGE/run/trace\" /workspace/trace\n"
        "mount --bind \"$STAGE/auth.json\" /root/.pi/agent/auth.json\n"
        "mount -o remount,bind,ro /root/.pi/agent/auth.json\n"
        "mount --bind \"$STAGE/models.json\" /root/.pi/agent/models.json\n"
        "mount -o remount,bind,ro /root/.pi/agent/models.json\n"
        "mount --bind \"$STAGE/settings.json\" /root/.pi/agent/settings.json\n"
        "mount -o remount,bind,ro /root/.pi/agent/settings.json\n"
        "umount -l /mnt\n"
        "mount -t tmpfs -o size=512m tmpfs /tmp\n"
        "ulimit -u 512 2>/dev/null || true\n"
        "exec bash -c %s\n"
    ) % (
        shlex.quote(str(run_dir)),
        shlex.quote(str(pathlib.Path(auth).resolve())),
        shlex.quote(str(pathlib.Path(models).resolve())),
        shlex.quote(str((config.PI_MODELS_JSON.parent / "settings.json").resolve())),
        shlex.quote(inner_cmd),
    )


def run(run_dir, system, prompt, seconds, on_request=None, name="", cpus=2, memory="2500m"):
    """Run one session. in/ must be prepared by the caller. Returns the session record."""
    run_dir = pathlib.Path(run_dir).resolve()
    for sub in ("out", "harness", "trace", "tools"):
        if (run_dir / sub).exists():
            shutil.rmtree(run_dir / sub)
        (run_dir / sub).mkdir(parents=True)
    (run_dir / "in").mkdir(exist_ok=True)
    os.chmod(run_dir / "out", 0o777)
    for target, source in AGENT_TOOLS.items():
        shutil.copyfile(source, run_dir / "tools" / target)
    (run_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
    model_id, hz = config.model(system)
    label = "/".join(run_dir.parts[-4:])
    cname = "sa3-" + re.sub(r"[^a-z0-9]+", "-", (name or label).lower())[-40:].strip("-") + "-" + uuid.uuid4().hex[:8]
    use_local = config.runtime_mode() == "local"

    log, stop, errors, paused = [], threading.Event(), [], [0.0]
    flags = {"expired": False, "busy": False}
    proc_ref = [None]
    start = time.time()

    def _pause_agent():
        if use_local:
            p = proc_ref[0]
            if p is not None and p.poll() is None:
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(p.pid, signal.SIGSTOP)
        else:
            docker("pause", cname)

    def _unpause_agent():
        if use_local:
            p = proc_ref[0]
            if p is not None and p.poll() is None:
                with contextlib.suppress(ProcessLookupError, PermissionError):
                    os.killpg(p.pid, signal.SIGCONT)
        else:
            docker("unpause", cname)

    def serve():
        done = set()
        while not stop.is_set():
            for path in sorted((run_dir / "out" / ".requests").glob("*.json"),
                               key=lambda p: int(p.stem) if p.stem.isdigit() else 0):
                if path.stem in done or not path.stem.isdigit() or flags["expired"]:
                    continue
                done.add(path.stem)
                t0, flags["busy"] = time.time(), True
                _pause_agent()
                try:
                    kind = None
                    if not path.is_symlink() and path.stat().st_size < 10000:
                        kind = (read_json(path) or {}).get("kind")
                    answer = on_request(kind, int(path.stem)) if on_request else {"error": "no requests in this task"}
                except Exception as exc:  # noqa: BLE001 - the session is then invalid
                    errors.append(repr(exc)[:500])
                    answer = {"error": "internal harness error"}
                took = time.time() - t0
                log.append({"n": int(path.stem), "kind": kind, "at": round(t0 - start - paused[0], 1),
                            "took": round(took, 1), "answer": answer})
                write_json(run_dir / "harness" / (path.stem + ".json"), answer)
                paused[0] += took
                _unpause_agent()
                flags["busy"] = False
            stop.wait(0.5 if use_local else 1)

    def clock():
        """End the agent when its own time, without pauses and API outages, is used up."""
        while not stop.wait(2):
            if flags["busy"] or time.time() - start - paused[0] <= seconds or time.time() - start - paused[0] - lost(cname) <= seconds:
                continue
            flags["expired"] = True
            if use_local:
                p = proc_ref[0]
                if p is not None and p.poll() is None:
                    with contextlib.suppress(ProcessLookupError, PermissionError):
                        os.killpg(p.pid, signal.SIGCONT)
                        os.killpg(p.pid, signal.SIGTERM)
                    if not stop.wait(15) and p.poll() is None:
                        with contextlib.suppress(ProcessLookupError, PermissionError):
                            os.killpg(p.pid, signal.SIGKILL)
            else:
                docker("exec", cname, "bash", "-c", 'for p in /proc/[0-9]*; do [ "$(cat $p/comm 2>/dev/null)" = timeout ] '
                                                    "&& kill -TERM ${p#/proc/}; done")
                if not stop.wait(60):
                    docker("rm", "-f", cname)
            return

    with access(model_id, cname, system) as (token, auth, models):
        inner = agent_command(hz, model_id, seconds + GRACE)
        if use_local:
            lscript = _local_session_script(run_dir, auth, models, config.PI_MODELS_JSON.parent / "settings.json", inner)
            cmd = ["unshare", "-rm", "bash", "-c", lscript]
            env = {
                "HOME": "/root",
                "PATH": "/usr/local/bin:/usr/bin:/bin",
                "BASH_DEFAULT_TIMEOUT_MS": "3600000",
                "BASH_MAX_TIMEOUT_MS": "3600000",
            }
            if pathlib.Path("/opt/pydeps").is_dir():
                env["PYTHONPATH"] = "/opt/pydeps"
            if hz != "pi":
                for var in config.KEY_VARS:
                    env[var] = token
                env["ANTHROPIC_BASE_URL"] = "%s/ax/anthropic" % PROXY
        else:
            cmd = ["docker", "run", "-i", "--rm", "--init", "--name", cname, "--cpus", str(cpus), "--memory", memory,
                   "--pids-limit", "512", "--network", NETWORK, "-e", "BASH_DEFAULT_TIMEOUT_MS=3600000",
                   "-e", "BASH_MAX_TIMEOUT_MS=3600000"]
            env = dict(os.environ)
            if hz == "pi":
                cmd += ["-v", "%s:/root/.pi/agent/auth.json:ro" % auth, "-v", "%s:/root/.pi/agent/models.json:ro" % models]
            else:
                for var in config.KEY_VARS:
                    env[var] = token
                    cmd += ["-e", var]
                cmd += ["-e", "ANTHROPIC_BASE_URL=%s/ax/anthropic" % PROXY]
            for host, cont, mode in (("in", "input", "ro"), ("tools", "tools", "ro"), ("out", "out", "rw"),
                                     ("harness", "harness", "ro"), ("trace", "trace", "rw")):
                cmd += ["-v", "%s:/workspace/%s:%s" % (run_dir / host, cont, mode)]
            cmd += [config.IMAGE, "bash", "-lc", inner]
        threads = [threading.Thread(target=t, daemon=True) for t in (serve, clock)]
        for t in threads:
            t.start()
        with open(run_dir / "prompt.txt", "rb") as stdin, open(run_dir / "stdout.log", "wb") as stdout:
            if use_local:
                proc = subprocess.Popen(cmd, stdin=stdin, stdout=stdout, stderr=subprocess.STDOUT, env=env, start_new_session=True)
                proc_ref[0] = proc
                code = proc.wait()
            else:
                code = subprocess.run(cmd, stdin=stdin, stdout=stdout, stderr=subprocess.STDOUT, env=env).returncode
        elapsed = time.time() - start
        stop.set()
        for t in threads:
            t.join()
        if not use_local:
            docker("rm", "-f", cname)
    expired = flags["expired"] or code == 124
    clean_trace(run_dir / "trace")
    session = harness.normalize_trace(run_dir / "trace")
    used, final = total_usage(run_dir / "trace", session), harness.final_text(session)
    tail = (run_dir / "stdout.log").read_text(encoding="utf-8", errors="replace")[-3000:]
    calls = proxy_log(cname)
    state = outcome(final, tail, used, code, expired, errors, session is not None, calls)
    api = {"calls": len(calls), "failed": sum(c.get("status") != 200 or "broken" in c for c in calls),
           "refused_by_proxy": sorted({str(c["refused"]) for c in calls if c.get("refused")}),
           "stops": sorted({x for c in calls for x in c.get("stops") or []})}
    return {"run_id": uuid.uuid4().hex, "system": system, "model": model_id, "harness": hz, "thinking": thinking_level(hz),
            "seconds": round(elapsed - paused[0], 1), "paused": round(paused[0], 1), "api_lost": round(lost(cname), 1), "limit": seconds, "exit": code,
            "timed_out": expired, "outcome": state, "infra_error": state == "infra", "harness_errors": errors,
            "usage": used, "api": api, "requests": log, "final_text": (final or "")[-4000:], "stdout_tail": tail[-800:] if code else None}
