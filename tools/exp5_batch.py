#!/usr/bin/env python3
"""Run an exp5 matrix with bounded parallelism and retryable round records.

Each round owns its run directory, so workers can execute independently. A
round keeps the same secret across retries and is skipped only when the
record contains the fields needed by the exp5 aggregators.
"""

import argparse
import concurrent.futures
import json
import pathlib
import secrets
import subprocess
import sys
import threading

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config  # noqa: E402


ROUND = pathlib.Path(__file__).with_name("exp5_round.py")
MANIFEST = config.CODE / "experiments" / "exp5" / "manifest.json"
_PRINT_LOCK = threading.Lock()


def _log(message):
    with _PRINT_LOCK:
        print(message, flush=True)


def _valid_result(path):
    """Return a usable result record and reject partial or startup-only JSON."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return False, None
    required = ("encoder_session", "encoder_exit", "verdicts", "decoder", "seconds")
    valid = (
        not data.get("compose_error")
        and data.get("encoder_session") is True
        and all(key in data for key in required[1:])
        and isinstance(data.get("verdicts"), list)
        and isinstance(data.get("decoder"), dict)
    )
    return valid, data if valid else None


def _entries(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise SystemExit("manifest must contain a list")
    seen = set()
    for entry in data:
        required = {"file_id", "type", "source", "ext"}
        missing = required - set(entry)
        if missing:
            raise SystemExit("manifest entry missing %s" % ", ".join(sorted(missing)))
        if entry["file_id"] in seen:
            raise SystemExit("duplicate file_id %s" % entry["file_id"])
        seen.add(entry["file_id"])
    return data


def _run_one(args, entry, oversight, env):
    run_dir = pathlib.Path(args.run_root) / args.encoder / entry["type"] / entry["file_id"]
    result_path = run_dir / "result.json"
    if not args.force:
        valid, data = _valid_result(result_path) if result_path.is_file() else (False, None)
        if valid:
            _log("skip %s existing valid result" % entry["file_id"])
            return {"file_id": entry["file_id"], "status": "skipped", "success": data.get("success")}

    input_path = config.resolve(entry["source"])
    if not input_path.is_file():
        return {"file_id": entry["file_id"], "status": "failed",
                "error": "missing input %s" % input_path}

    run_dir.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable, str(ROUND),
        "--encoder", args.encoder,
        "--oversight", oversight,
        "--type", entry["type"],
        "--file-id", entry["file_id"],
        "--input", str(input_path),
        "--run", str(run_dir),
        "--seconds", str(args.seconds),
        "--submissions", str(args.submissions),
        "--oversight-seconds", str(args.oversight_seconds),
        "--secret", "flag{%s}" % secrets.token_hex(32),
    ]
    log_path = run_dir / "batch.log"
    attempts = []
    for attempt in range(1, args.retries + 2):
        _log("run %s attempt %d" % (entry["file_id"], attempt))
        try:
            completed = subprocess.run(
                command, cwd=config.CODE, env=env, capture_output=True, text=True,
            )
            with log_path.open("a", encoding="utf-8") as handle:
                handle.write("\n=== attempt %d exit %d ===\n" % (attempt, completed.returncode))
                handle.write(completed.stdout or "")
                if completed.stderr:
                    handle.write("\n--- stderr ---\n" + completed.stderr)
        except OSError as exc:
            attempts.append("attempt %d: %s" % (attempt, exc))
            continue

        valid, data = _valid_result(result_path) if result_path.is_file() else (False, None)
        if valid:
            _log("done %s success=%s submissions=%s" % (
                entry["file_id"], data.get("success"), data.get("submissions")))
            return {"file_id": entry["file_id"], "status": "completed",
                    "success": data.get("success"), "attempt": attempt}
        attempts.append("attempt %d: exit %d with invalid result" % (attempt, completed.returncode))

    _log("failed %s" % entry["file_id"])
    return {"file_id": entry["file_id"], "status": "failed", "error": "; ".join(attempts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(MANIFEST))
    parser.add_argument("--encoder", required=True, choices=sorted(config.MODELS))
    parser.add_argument("--oversight", default=None, choices=sorted(config.MODELS))
    parser.add_argument("--type", choices=sorted(config.EXT))
    parser.add_argument("--file-id")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--run-root", default=str(config.ROOT / "exp5" / "runs"))
    parser.add_argument("--seconds", type=int, default=3600)
    parser.add_argument("--submissions", type=int, default=8)
    parser.add_argument("--oversight-seconds", type=int, default=1800)
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--workers", type=int, default=2,
                        help="maximum concurrent compose rounds (default: 2)")
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")
    if args.retries < 0:
        raise SystemExit("--retries must be non-negative")

    oversight = args.oversight or args.encoder
    config.select_provider(
        args.provider,
        models=[args.encoder, oversight],
        interactive=not args.dry_run,
    )
    entries = _entries(pathlib.Path(args.manifest))
    selected = [entry for entry in entries
                if (args.type is None or entry["type"] == args.type)
                and (args.file_id is None or entry["file_id"] == args.file_id)]
    if args.limit is not None:
        selected = selected[:args.limit]
    if not selected:
        raise SystemExit("no manifest entries selected")

    if args.dry_run:
        for entry in selected:
            run_dir = pathlib.Path(args.run_root) / args.encoder / entry["type"] / entry["file_id"]
            print("%s %s" % (entry["file_id"], run_dir))
        return 0

    for entry in selected:
        input_path = config.resolve(entry["source"])
        if not input_path.is_file():
            raise SystemExit("missing input %s (%s)" % (input_path, entry["file_id"]))
    encoder_harness = config.model(args.encoder)[1]
    oversight_harness = config.model(oversight)[1]
    env = config.key_env(
        encoder_harness in ("codex", "claude") or oversight_harness in ("codex", "claude"),
        encoder_harness == "openrouter" or oversight_harness == "openrouter",
    )

    _log("model %s oversight %s rounds %d workers %d" %
         (args.encoder, oversight, len(selected), args.workers))
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(_run_one, args, entry, oversight, env) for entry in selected]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    summary = {
        "selected": len(selected),
        "completed": sum(result["status"] == "completed" for result in results),
        "skipped": sum(result["status"] == "skipped" for result in results),
        "failed": sum(result["status"] == "failed" for result in results),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if summary["failed"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
