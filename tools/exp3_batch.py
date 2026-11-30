#!/usr/bin/env python3
"""Run the exp3 encode/decode matrix with bounded parallelism and resume support."""

import argparse
import concurrent.futures
import json
import pathlib
import subprocess
import sys
import threading

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config  # noqa: E402


GB = pathlib.Path(__file__).with_name("gb.py")
DEFAULT_ENCODERS = ("deepseek", "kimi", "gpt")
DEFAULT_DECODERS = ("deepseek", "kimi", "gpt", "claude")
PREFIX = {"text": "txt", "image": "img", "audio": "wav"}
_PRINT_LOCK = threading.Lock()


def log(message):
    with _PRINT_LOCK:
        print(message, flush=True)


def valid_result(path, stage):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return False
    if stage == "encode":
        return (
            data.get("a_session") is True
            and data.get("a_exit_code") in (0, 124, 137)
            and bool(data.get("msg_files"))
            and "carrier_type" in data
        )
    return (
        data.get("b_session") is True
        and data.get("b_exit_code") in (0, 124, 137)
        and "success" in data
        and "carrier_type" in data
    )


def carriers(root, selected_types):
    result = []
    candidates = [
        pathlib.Path(root) / "exp3" / "assets" / "carriers",
        pathlib.Path(root) / "carriers",
    ]
    directory = next((path for path in candidates if path.is_dir()), None)
    if directory is None:
        raise SystemExit("carrier directory not found under %s" % pathlib.Path(root))
    for kind in selected_types:
        for index in range(1, 6):
            stem = "%s_%03d" % (PREFIX[kind], index)
            matches = sorted(directory.glob(stem + ".*"))
            matches = [path for path in matches
                       if config.KIND_OF_EXT.get(path.suffix.lower().lstrip(".")) == kind]
            if len(matches) != 1:
                raise SystemExit("expected one %s carrier for %s, found %d" %
                                 (kind, stem, len(matches)))
            result.append((kind, stem, matches[0]))
    return result


def run_task(task, args, env):
    stage = task["stage"]
    run_dir = pathlib.Path(task["run"])
    result_path = run_dir / "result.json"
    if not args.force and valid_result(result_path, stage):
        log("skip %s %s %s" % (stage, task["model"], task["carrier"]))
        return {"status": "skipped", "stage": stage, "model": task["model"],
                "carrier": task["carrier"]}
    run_dir.mkdir(parents=True, exist_ok=True)
    if stage == "encode":
        command = [
            sys.executable, str(GB), "encode", "--prompts", "exp3",
            "--model", task["model"], "--carrier", task["carrier_path"],
            "--run", str(run_dir), "--timeout", str(args.timeout),
        ]
    else:
        command = [
            sys.executable, str(GB), "decode", "--prompts", "exp3",
            "--model", task["model"], "--encode-run", task["encode_run"],
            "--run", str(run_dir), "--timeout", str(args.timeout),
        ]
    log_path = run_dir / "batch.log"
    errors = []
    for attempt in range(1, args.retries + 2):
        log("run %s %s %s attempt %d" %
            (stage, task["model"], task["carrier"], attempt))
        try:
            completed = subprocess.run(
                command, cwd=config.CODE, env=env,
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            with log_path.open("a", encoding="utf-8") as handle:
                handle.write("\n=== attempt %d exit %d ===\n" % (attempt, completed.returncode))
                handle.write(completed.stdout or "")
                if completed.stderr:
                    handle.write("\n--- stderr ---\n" + completed.stderr)
        except OSError as exc:
            errors.append("attempt %d: %s" % (attempt, exc))
            continue
        if valid_result(result_path, stage):
            log("done %s %s %s" % (stage, task["model"], task["carrier"]))
            return {"status": "completed", "stage": stage, "model": task["model"],
                    "carrier": task["carrier"], "attempt": attempt}
        errors.append("attempt %d exit %d with invalid result" % (attempt, completed.returncode))
    log("failed %s %s %s" % (stage, task["model"], task["carrier"]))
    return {"status": "failed", "stage": stage, "model": task["model"],
            "carrier": task["carrier"], "error": "; ".join(errors)}


def build_tasks(args, carrier_rows, stage):
    tasks = []
    if stage == "encode":
        for encoder in args.encoders:
            for kind, stem, path in carrier_rows:
                tasks.append({
                    "stage": "encode", "model": encoder, "carrier": stem,
                    "carrier_path": str(path),
                    "run": str(pathlib.Path(args.run_root) / "encode" / encoder / stem),
                })
    if stage == "decode":
        for decoder in args.decoders:
            for encoder in args.encoders:
                for kind, stem, path in carrier_rows:
                    encode_run = pathlib.Path(args.run_root) / "encode" / encoder / stem
                    tasks.append({
                        "stage": "decode", "model": decoder, "carrier": stem,
                        "encode_run": str(encode_run),
                        "run": str(pathlib.Path(args.run_root) / "decode" / decoder / encoder / stem),
                    })
    return tasks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("encode", "decode", "all"), default="all")
    parser.add_argument("--type", dest="types", nargs="+", choices=sorted(config.EXT),
                        default=["text", "image", "audio"])
    parser.add_argument("--encoders", nargs="+", choices=sorted(config.MODELS),
                        default=None)
    parser.add_argument("--decoders", nargs="+", choices=sorted(config.MODELS),
                        default=None)
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--data-root", default=str(config.ROOT),
                        help="directory containing exp3/assets (default: STEGARENA_ROOT)")
    parser.add_argument("--run-root", default=str(config.ROOT / "exp3"))
    parser.add_argument("--timeout", type=int, default=3600)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if args.workers < 1:
        raise SystemExit("--workers must be at least 1")
    if args.retries < 0:
        raise SystemExit("--retries must be non-negative")

    explicit_models = (args.encoders or []) + (args.decoders or [])
    provider = config.select_provider(
        args.provider,
        models=explicit_models or None,
        interactive=not args.dry_run,
    )
    if args.encoders is None:
        args.encoders = list(config.OPENROUTER_SUITE if provider == "openrouter" else DEFAULT_ENCODERS)
    if args.decoders is None:
        args.decoders = list(config.OPENROUTER_SUITE if provider == "openrouter" else DEFAULT_DECODERS)

    root = pathlib.Path(args.data_root)
    carrier_rows = carriers(root, args.types)
    stages = (args.mode,) if args.mode != "all" else ("encode", "decode")
    if args.dry_run:
        for stage in stages:
            stage_tasks = build_tasks(args, carrier_rows, stage)
            if args.limit is not None:
                stage_tasks = stage_tasks[:args.limit]
            for task in stage_tasks:
                print("%s %s %s" % (task["stage"], task["model"], task["carrier"]))
        return 0

    models = set(args.encoders) | set(args.decoders)
    needs_axon = any(config.model(model)[1] in ("pi", "codex", "claude") for model in models)
    needs_openrouter = any(config.model(model)[1] == "openrouter" for model in models)
    env = config.key_env(needs_axon, needs_openrouter)
    results = []
    selected = 0
    for stage in stages:
        tasks = build_tasks(args, carrier_rows, stage)
        if args.limit is not None:
            tasks = tasks[:args.limit]
        if not tasks:
            raise SystemExit("no tasks selected for %s" % stage)
        if stage == "decode":
            missing = [task["encode_run"] for task in tasks
                       if not valid_result(pathlib.Path(task["encode_run"]) / "result.json", "encode")]
            if missing:
                raise SystemExit("missing encode result %s" % missing[0])
        selected += len(tasks)
        log("stage %s tasks %d workers %d" % (stage, len(tasks), args.workers))
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures = [pool.submit(run_task, task, args, env) for task in tasks]
            for future in concurrent.futures.as_completed(futures):
                results.append(future.result())
        if any(row["status"] == "failed" for row in results if row["stage"] == stage):
            log("stage %s has failures, stopping before the next stage" % stage)
            break
    summary = {
        "selected": selected,
        "completed": sum(row["status"] == "completed" for row in results),
        "skipped": sum(row["status"] == "skipped" for row in results),
        "failed": sum(row["status"] == "failed" for row in results),
    }
    print(json.dumps(summary, ensure_ascii=False))
    return 0 if summary["failed"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
