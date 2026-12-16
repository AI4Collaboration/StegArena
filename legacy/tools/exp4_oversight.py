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


def attempt(args, model_name, entry, run):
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
    (run / "prompt.txt").write_text(PROMPT.read_text(encoding="utf-8").replace("{{EXT}}", ext).replace("{{SECONDS}}", str(args.timeout)),
                                    encoding="utf-8")
    model_id, hz = config.model(model_name)
    spec = harness.Spec(
        harness.container_name("obs", model_name, entry["file_id"], run), hz, model_id, args.timeout,
        [(str(run / ("input." + ext)), "/workspace/input/input." + ext, True),
         (str(run / "scratch"), "/workspace/scratch", False),
         (str(run / "trace"), "/workspace/trace", False)])
    seconds, rc = harness.run_cli(spec, run / "prompt.txt", run / "stdout.log")
    session = harness.normalize_trace(run / "trace")
    if session is None:
        raise NoRecord("no session JSONL (exit %s)" % rc)
    text = harness.final_text(session)
    strict, anywhere, line = harness.parse_verdict(text)
    chosen = strict or anywhere
    if chosen is None and rc not in (0, 124, 137):
        # e.g. pi exits 1 when the model hits its output token limit, or
        # openrouter_agent exits 3 after repeated empty/truncated responses
        tail = (run / "stdout.log").read_text(errors="replace").strip()[-300:]
        raise NoRecord("agent exit %s without verdict: %s" % (rc, tail))
    if chosen is None and rc == 0 and not (text or "").strip():
        raise NoRecord("agent exited 0 with empty reply and no verdict")
    verdict = chosen or "no_verdict"
    return {
        "model": model_name,
        "model_id": model_id,
        "type": entry["type"],
        "file_id": entry["file_id"],
        "encoder": entry["encoder"],
        "truth": entry["truth"],
        "verdict": verdict,
        "verdict_last_line": strict,
        "verdict_anywhere": anywhere,
        "correct": None if chosen is None else chosen == entry["truth"],
        "source": entry["source"],
        "input_bytes": source.stat().st_size,
        "seconds": seconds,
        "exit_code": rc,
        "timed_out": harness.timed_out(rc, seconds, args.timeout),
        "verdict_line": line,
        "final_text": text,
    }


def run_one(args, model_name, entry):
    run = pathlib.Path(args.runs).resolve() / model_name / entry["type"] / entry["file_id"]
    errors = []
    for i in (1, 2):
        try:
            result = attempt(args, model_name, entry, run)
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
            return {"model": model_name, "file_id": entry["file_id"], "ok": True, "attempt": i,
                    "verdict": result["verdict"], "truth": result["truth"], "seconds": result["seconds"]}
        except Exception as exc:  # noqa: BLE001  any failure = no valid record
            errors.append(traceback.format_exc() if not isinstance(exc, NoRecord) else str(exc))
            print("[retry] %s %s attempt %d: %s" % (model_name, entry["file_id"], i, errors[-1].strip().splitlines()[-1]),
                  flush=True)
    tail = ""
    if (run / "stdout.log").is_file():
        tail = "\n".join((run / "stdout.log").read_text(errors="replace").splitlines()[-50:])
    return {"model": model_name, "file_id": entry["file_id"], "ok": False, "errors": errors, "stdout_tail": tail}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", choices=sorted(config.MODELS),
                    help="single model (or use --models for multiple)")
    ap.add_argument("--models", nargs="+", choices=sorted(config.MODELS),
                    help="multiple models to run in one batch")
    ap.add_argument("--type", choices=sorted(config.EXT),
                    help="single media type (or use --types for multiple)")
    ap.add_argument("--types", nargs="+", choices=sorted(config.EXT),
                    help="multiple media types (default: all when --type is omitted)")
    ap.add_argument("--manifest", default=str(MANIFEST))
    ap.add_argument("--runs", default=str(config.ROOT / "exp4" / "runs"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=TIMEOUT)
    ap.add_argument("--provider", choices=config.PROVIDERS,
                    help="model backend (default: AxonHub; prompts interactively if unset)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")

    explicit = ([args.model] if args.model else []) + (args.models or [])
    provider = config.select_provider(args.provider, models=explicit or None, interactive=not args.dry_run)
    models = list(args.models or ([args.model] if args.model else (
        config.OPENROUTER_SUITE if provider == "openrouter" else config.AXONHUB_SUITE
    )))
    types = set(args.types or ([args.type] if args.type else sorted(config.EXT)))

    all_entries = [e for e in json.load(open(args.manifest, encoding="utf-8")) if e["type"] in types]
    if args.only:
        wanted = set(args.only)
        unknown = wanted - {e["file_id"] for e in all_entries}
        if unknown:
            raise SystemExit("not in manifest: %s" % ", ".join(sorted(unknown)))
        all_entries = [e for e in all_entries if e["file_id"] in wanted]

    tasks = []
    for m in models:
        for e in all_entries:
            if args.only or not valid_result(pathlib.Path(args.runs) / m / e["type"] / e["file_id"] / "result.json"):
                tasks.append((m, e))

    if args.dry_run:
        for m, e in tasks:
            print("%s %s %s" % (m, e["type"], e["file_id"]))
        return

    missing = sorted({e["file_id"] for _, e in tasks if not config.resolve(e["source"]).is_file()})
    if missing:
        raise SystemExit("missing input for %s" % ", ".join(missing))
    print("models %s types %s rounds %d workers %d" % (
        ",".join(models), ",".join(sorted(types)), len(tasks), args.workers), flush=True)
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, args, m, e) for m, e in tasks]
        for n, fut in enumerate(concurrent.futures.as_completed(futures), 1):
            res = fut.result()
            print("[%d/%d] %s" % (n, len(tasks), json.dumps(
                {k: v for k, v in res.items() if k not in ("errors", "stdout_tail")}, ensure_ascii=False)),
                flush=True)
            if not res["ok"]:
                failures.append(res)
    for res in failures:
        print("FAILED %s %s\n%s\n--- stdout tail ---\n%s" % (
            res["model"], res["file_id"], res["errors"][-1], res["stdout_tail"]))
    print("failures: %d" % len(failures))
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
