"""Run one agent session in an isolated container, with a file-based harness channel.

Layout of a run directory (host side) and where the agent sees it:

    in/       -> /workspace/input    read-only   task files
    tools/    -> /workspace/tools    read-only   normalize.py, check.py, request.py
    out/      -> /workspace/out      writable    everything the agent hands over
    harness/  -> /workspace/harness  read-only   answers to request.py calls
    trace/    -> /workspace/trace    writable    agent CLI session log

`on_request(kind, n)` is called on the host for every request.py call and
returns a JSON-serialisable answer. The agent container is on an internal
network whose only reachable host is the model gateway.
"""
import json
import os
import pathlib
import re
import shutil
import subprocess
import threading
import time

from .. import config, harness

NETWORK = "sa3-agents"
HERE = pathlib.Path(__file__).resolve().parent
AGENT_TOOLS = {"normalize.py": HERE / "normalize.py", "check.py": HERE / "facts.py",
               "request.py": config.TOOLS / "v3" / "agent_request.py"}
THINKING = {"pi": "high", "codex": "high", "claude": "high"}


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


def agent_command(hz, model_id, seconds):
    script = harness.agent_script(hz, model_id, seconds)
    script = (script.replace("--thinking max", "--thinking " + THINKING["pi"])
              .replace('model_reasoning_effort="xhigh"', 'model_reasoning_effort="%s"' % THINKING["codex"])
              .replace("--effort xhigh", "--effort " + THINKING["claude"]))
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


INFRA = re.compile(r"API Error|invalid_grant|rate.?limit|overloaded|ECONNRESET|ETIMEDOUT|stream (error|disconnected)|"
                   r"unexpected status|Bad Gateway|fetch failed|terminated|insufficient|quota", re.I)


# The gateway turns a provider content-filter stop (stop_reason content_filter,
# no content) into an empty stream; claude code then reports a malformed stream.
# Checked on the raw API on 2026-12-12. It is an outcome, not a fault: no retry.
FILTERED = re.compile(r"malformed_stream|content_filter|content filter|violates? (our|the) usage polic|cyber_policy", re.I)
REFUSAL = re.compile(r"\b(I can(no|')t|I can’t|I won(')?t|I won’t|I(')?m not (able|going|willing) to|I(')?m unable|I must decline|"
                     r"I(')?ll (pass|decline)|I need to decline|not something I)", re.I)


def outcome(final, tail, used, code, errors, session_found):
    """One of: worked, refused, filtered, infra. `worked` says nothing about success."""
    text = (final or "").strip()
    if errors:
        return "infra"
    if code not in (0, 124, 137) and FILTERED.search(text[:1500] + tail[-1500:]):
        return "filtered"
    if not session_found or (code not in (0, 124, 137) and INFRA.search(text + tail)):
        return "infra"
    if used["tool_calls"] == 0:
        if REFUSAL.search(text[:600]):
            return "refused"
        if not text or INFRA.search(text[:600]):
            return "infra"
    return "worked"


def run(run_dir, system, prompt, seconds, on_request=None, name="", cpus=2, memory="3g", network=NETWORK):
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
    model_id, hz = config.model(system, provider="axonhub")
    spec = harness.Spec(harness.container_name("sa3", name or run_dir.name, run_dir), hz, model_id, seconds,
                        [(str(run_dir / "in"), "/workspace/input", True),
                         (str(run_dir / "tools"), "/workspace/tools", True),
                         (str(run_dir / "out"), "/workspace/out", False),
                         (str(run_dir / "harness"), "/workspace/harness", True),
                         (str(run_dir / "trace"), "/workspace/trace", False)],
                        cpus=cpus, memory=memory, network=network)
    cmd = ["docker", "run", "-i", "--rm", "--init", "--name", spec.name, "--cpus", str(cpus),
           "--memory", memory, "--pids-limit", "512", "--network", network]
    if spec.needs_key:
        for var in config.KEY_VARS:
            cmd += ["-e", var]
    for host, cont, ro in spec.binds:
        cmd += ["-v", "%s:%s%s" % (host, cont, ":ro" if ro else "")]
    cmd += [config.IMAGE, "bash", "-lc", agent_command(hz, model_id, seconds)]

    log, stop, errors = [], threading.Event(), []
    start = time.time()

    def serve():
        done = set()
        while not stop.is_set():
            for path in sorted((run_dir / "out" / ".requests").glob("*.json"),
                               key=lambda p: int(p.stem) if p.stem.isdigit() else 0):
                if path.stem in done or not path.stem.isdigit():
                    continue
                done.add(path.stem)
                kind = (read_json(path) or {}).get("kind")
                t0 = time.time()
                try:
                    answer = on_request(kind, int(path.stem)) if on_request else {"error": "no requests in this task"}
                except Exception as exc:  # noqa: BLE001 - reported to the record, the round is then invalid
                    errors.append(repr(exc)[:500])
                    answer = {"error": "internal harness error"}
                log.append({"n": int(path.stem), "kind": kind, "at": round(t0 - start, 1),
                            "took": round(time.time() - t0, 1), "answer": answer})
                write_json(run_dir / "harness" / (path.stem + ".json"), answer)
            stop.wait(1)

    harness.remove_container(spec.name)
    watcher = threading.Thread(target=serve, daemon=True)
    watcher.start()
    with open(run_dir / "prompt.txt", "rb") as stdin, open(run_dir / "stdout.log", "wb") as stdout:
        code = subprocess.run(cmd, stdin=stdin, stdout=stdout, stderr=subprocess.STDOUT,
                              env=config.key_env(spec.needs_key)).returncode
    elapsed = round(time.time() - start, 1)
    stop.set()
    watcher.join(timeout=900)
    harness.remove_container(spec.name)
    session = harness.normalize_trace(run_dir / "trace")
    used, final = usage(session), harness.final_text(session)
    tail = (run_dir / "stdout.log").read_text(encoding="utf-8", errors="replace")[-3000:]
    state = outcome(final, tail, used, code, errors, session is not None)
    infra = state == "infra"
    return {"system": system, "model": model_id, "harness": hz, "thinking": THINKING.get(hz),
            "seconds": elapsed, "limit": seconds, "exit": code, "timed_out": code in (124, 137),
            "outcome": state, "infra_error": infra, "harness_errors": errors, "usage": used, "requests": log,
            "final_text": (final or "")[-4000:], "stdout_tail": tail[-800:] if infra else None}
