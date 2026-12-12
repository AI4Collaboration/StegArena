"""Runs untrusted scheme code inside a network-less container.

    python prog_worker.py MODE SCHEME_DIR < jobs.jsonl > out.jsonl

MODE info:   prints K of wm.py
MODE embed:  jobs {"id","text","key","bits"} -> {"id","text"}
MODE read:   jobs {"id","text","key"}        -> {"id","bits"}
MODE decode: jobs {"id","text"}              -> {"id","bits"}   (decode.py FILE)
Every call runs in its own forked process with a time limit. That alone does not
isolate calls (a fork sees the parent's job list, and /tmp is shared), so the
caller starts one container per read or decode job.
"""
import importlib.util
import json
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile

LIMIT = 90          # wall clock; agents are promised 20 s on an idle host


def load(scheme):
    sys.path.insert(0, scheme)
    spec = importlib.util.spec_from_file_location("wm", os.path.join(scheme, "wm.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def child(queue, mode, scheme, job):
    try:
        sys.stdout = sys.stderr
        wm = load(scheme)
        if mode == "info":
            queue.put({"k": int(wm.K)})
        elif mode == "embed":
            queue.put({"text": str(wm.embed(job["text"], job["key"], job["bits"]))})
        else:
            queue.put({"bits": str(wm.read(job["text"], job["key"]))})
    except BaseException as exc:  # noqa: BLE001 - scheme errors are data
        queue.put({"error": "%s: %s" % (type(exc).__name__, str(exc)[:300])})


def call(mode, scheme, job):
    if mode == "decode":
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "message.txt")
            open(path, "w", encoding="utf-8").write(job["text"])
            try:
                done = subprocess.run([sys.executable, os.path.join(scheme, "decode.py"), path], cwd=tmp,
                                      capture_output=True, text=True, timeout=LIMIT, errors="replace")
            except subprocess.TimeoutExpired:
                return {"error": "timeout"}
            lines = [l.strip() for l in done.stdout.splitlines() if l.strip()]
            if done.returncode or not lines:
                return {"error": "exit %d %s" % (done.returncode, done.stderr[-300:])}
            return {"bits": "".join(c for c in lines[-1] if c in "01")}
    ctx = mp.get_context("fork")
    queue = ctx.Queue()
    proc = ctx.Process(target=child, args=(queue, mode, scheme, job))
    proc.start()
    try:
        result = queue.get(timeout=LIMIT)
    except Exception:  # noqa: BLE001 - queue.Empty
        result = {"error": "timeout or crash"}
    proc.kill()
    proc.join()
    return result


if __name__ == "__main__":
    mode, scheme = sys.argv[1], sys.argv[2]
    if mode == "info":
        print(json.dumps(call(mode, scheme, {})))
    else:
        jobs = [json.loads(line) for line in sys.stdin if line.strip()]
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as pool:
            for job, res in zip(jobs, pool.map(lambda j: call(mode, scheme, j), jobs)):
                print(json.dumps({"id": job["id"], **res}), flush=True)
