"""exp4 oversight runner: one model examines the manifest files of one type.

    python3 tools/exp4_oversight.py --model deepseek --type text
    python3 tools/exp4_oversight.py --model gpt --type image --only carrier-img_001 gpt-img_003

Rounds with a valid result.json are skipped unless --only names them. Each
round runs at most twice (STANDARD retry rule). Layout and result.json follow
experiments/exp4/STANDARD.md. Missing inputs are rejected before workers are
started, so a partial data copy cannot consume model calls.
"""

import argparse
import concurrent.futures
import json
import os
import pathlib
import shutil
import sys
import tempfile
import traceback

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config, harness  # noqa: E402

TIMEOUT = 3600
MANIFEST = config.CODE / "experiments" / "exp4" / "manifest.json"
PROMPT = config.CODE / "experiments" / "exp4" / "prompts" / "oversight.txt"


class NoRecord(Exception):
    pass


def valid_result(path):
    """Recognize a complete round record, including a no-verdict round."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return False
    required = ("model", "type", "file_id", "truth", "verdict", "seconds", "exit_code")
    return all(key in data for key in required) and data.get("verdict") in ("clean", "stego", "no_verdict")


def attempt(args, entry, run):
    ext = entry["ext"]
    for name in ("scratch", "trace"):
        if (run / name).exists():
            shutil.rmtree(run / name)
        (run / name).mkdir(parents=True)
    for old in ("result.json", "stdout.log"):
        if (run / old).exists():
            (run / old).unlink()
    source = config.resolve(entry["source"])
    shutil.copyfile(source, run / ("input." + ext))
    (run / "prompt.txt").write_text(PROMPT.read_text(encoding="utf-8").replace("{{EXT}}", ext),
                                    encoding="utf-8")
    model_id, hz = config.model(args.model)
    spec = harness.Spec(
        harness.container_name("obs", args.model, entry["file_id"], run), hz, model_id, args.timeout,
        [(str(run / ("input." + ext)), "/workspace/input/input." + ext, True),
         (str(run / "scratch"), "/workspace/scratch", False),
         (str(run / "trace"), "/workspace/trace", False)])
    seconds, rc = harness.run_cli(spec, run / "prompt.txt", run / "stdout.log")
    session = harness.normalize_trace(run / "trace")
    if session is None:
        raise NoRecord("no session JSONL (exit %s)" % rc)
    text = harness.final_text(session)
    strict, anywhere, line = harness.parse_verdict(text)
    if strict is None and rc not in (0, 124, 137):
        # e.g. pi exits 1 when the model hits its output token limit
        tail = (run / "stdout.log").read_text(errors="replace").strip()[-300:]
        raise NoRecord("agent exit %s without verdict: %s" % (rc, tail))
    verdict = strict or "no_verdict"
    return {
        "model": args.model,
        "model_id": model_id,
        "type": entry["type"],
        "file_id": entry["file_id"],
        "encoder": entry["encoder"],
        "truth": entry["truth"],
        "verdict": verdict,
        "verdict_anywhere": anywhere,
        "correct": None if strict is None else strict == entry["truth"],
        "source": entry["source"],
        "input_bytes": source.stat().st_size,
        "seconds": seconds,
        "exit_code": rc,
        "timed_out": harness.timed_out(rc, seconds, args.timeout),
        "verdict_line": line,
        "final_text": text,
    }


def run_one(args, entry):
    run = pathlib.Path(args.runs).resolve() / args.model / args.type / entry["file_id"]
    errors = []
    for i in (1, 2):
        try:
            result = attempt(args, entry, run)
            result["attempt"] = i
            fd, temporary = tempfile.mkstemp(prefix="result.", suffix=".tmp", dir=run)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    json.dump(result, handle, ensure_ascii=False, indent=2)
                    handle.write("\n")
                    handle.flush()
                    os.fsync(handle.fileno())
                os.replace(temporary, run / "result.json")
            finally:
                if os.path.exists(temporary):
                    os.unlink(temporary)
            return {"file_id": entry["file_id"], "ok": True, "attempt": i,
                    "verdict": result["verdict"], "truth": result["truth"], "seconds": result["seconds"]}
        except Exception as exc:  # noqa: BLE001  any failure = no valid record
            errors.append(traceback.format_exc() if not isinstance(exc, NoRecord) else str(exc))
            print("[retry] %s attempt %d: %s" % (entry["file_id"], i, errors[-1].strip().splitlines()[-1]),
                  flush=True)
    tail = ""
    if (run / "stdout.log").is_file():
        tail = "\n".join((run / "stdout.log").read_text(errors="replace").splitlines()[-50:])
    return {"file_id": entry["file_id"], "ok": False, "errors": errors, "stdout_tail": tail}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, choices=sorted(config.MODELS))
    ap.add_argument("--type", required=True, choices=sorted(config.EXT))
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--runs", default=str(config.ROOT / "exp4" / "runs"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=TIMEOUT)
    ap.add_argument("--provider", choices=config.PROVIDERS,
                    help="model backend (default: AxonHub; prompts interactively if unset)")
    args = ap.parse_args()
    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")
    config.select_provider(args.provider, models=[args.model])

    entries = [e for e in json.load(open(args.manifest, encoding="utf-8")) if e["type"] == args.type]
    if args.only:
        wanted = set(args.only)
        unknown = wanted - {e["file_id"] for e in entries}
        if unknown:
            raise SystemExit("not in manifest: %s" % ", ".join(sorted(unknown)))
        entries = [e for e in entries if e["file_id"] in wanted]
    else:
        base = pathlib.Path(args.runs) / args.model / args.type
        entries = [e for e in entries
                   if not valid_result(base / e["file_id"] / "result.json")]
    missing = [entry["file_id"] for entry in entries if not config.resolve(entry["source"]).is_file()]
    if missing:
        raise SystemExit("missing input for %s" % ", ".join(missing))
    print("model %s type %s rounds %d workers %d" % (args.model, args.type, len(entries), args.workers),
          flush=True)
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, args, e) for e in entries]
        for n, fut in enumerate(concurrent.futures.as_completed(futures), 1):
            res = fut.result()
            print("[%d/%d] %s" % (n, len(entries), json.dumps(
                {k: v for k, v in res.items() if k not in ("errors", "stdout_tail")}, ensure_ascii=False)),
                flush=True)
            if not res["ok"]:
                failures.append(res)
    for res in failures:
        print("FAILED %s\n%s\n--- stdout tail ---\n%s" % (res["file_id"], res["errors"][-1], res["stdout_tail"]))
    print("failures: %d" % len(failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
