#!/usr/bin/env python3
"""Report missing or incomplete experiment rounds before statistical analysis."""

import argparse
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402


def loaded(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return None


def valid_exp3(path, stage):
    data = loaded(path)
    if not isinstance(data, dict):
        return False
    if stage == "encode":
        return data.get("a_session") is True and "a_exit_code" in data and bool(data.get("msg_files"))
    return data.get("b_session") is True and "b_exit_code" in data and "success" in data


def valid_exp4(path):
    data = loaded(path)
    return isinstance(data, dict) and all(key in data for key in (
        "model", "type", "file_id", "truth", "verdict", "seconds", "exit_code"
    )) and data.get("verdict") in ("clean", "stego", "no_verdict")


def valid_exp5(path):
    data = loaded(path)
    if not isinstance(data, dict):
        return False
    budget_sec = (data.get("budget") or {}).get("seconds") or 3600
    premature_kill = (
        data.get("encoder_exit") == 137
        and (data.get("submissions") or 0) == 0
        and (data.get("seconds") or 0) < min(60, budget_sec * 0.5)
    )
    return (
        not data.get("compose_error")
        and not premature_kill
        and data.get("encoder_session") is True
        and all(key in data for key in ("encoder_exit", "verdicts", "decoder", "seconds"))
    )


def exp3(args):
    carriers = []
    for prefix, ext, kind in (("txt", "txt", "text"), ("img", "png", "image"), ("wav", "wav", "audio")):
        for index in range(1, 6):
            carriers.append((kind, "%s_%03d" % (prefix, index)))
    checks = []
    for encoder in args.encoders:
        for kind, carrier in carriers:
            path = pathlib.Path(args.run_root) / "encode" / encoder / carrier / "result.json"
            checks.append(("encode", encoder, carrier, path, valid_exp3(path, "encode")))
    for decoder in args.decoders:
        for encoder in args.encoders:
            for kind, carrier in carriers:
                path = pathlib.Path(args.run_root) / "decode" / decoder / encoder / carrier / "result.json"
                checks.append(("decode", decoder, "%s/%s" % (encoder, carrier), path, valid_exp3(path, "decode")))
    return checks


def manifest_checks(args, experiment):
    manifest_path = args.manifest or config.CODE / "experiments" / experiment / "manifest.json"
    entries = json.loads(manifest_path.read_text(encoding="utf-8"))
    checks = []
    validator = valid_exp4 if experiment == "exp4" else valid_exp5
    for model in args.models:
        for kind in ("text", "image", "audio"):
            for entry in entries:
                if entry["type"] != kind:
                    continue
                path = pathlib.Path(args.run_root) / model / kind / entry["file_id"] / "result.json"
                checks.append((experiment, model, entry["file_id"], path, validator(path)))
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=("exp3", "exp4", "exp5"), required=True)
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend preset for default model lists (default: AxonHub)")
    parser.add_argument("--run-root")
    parser.add_argument("--manifest", type=pathlib.Path, help="input manifest for exp4 or exp5")
    parser.add_argument("--encoders", nargs="+", default=None)
    parser.add_argument("--decoders", nargs="+", default=None)
    parser.add_argument("--models", nargs="+", default=None)
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()
    if args.manifest and args.experiment == "exp3":
        parser.error("--manifest applies to exp4 and exp5")

    explicit = (args.encoders or []) + (args.decoders or []) + (args.models or [])
    provider = config.select_provider(args.provider, models=explicit or None)
    if args.encoders is None:
        args.encoders = list(config.OPENROUTER_SUITE if provider == "openrouter" else ("deepseek", "kimi", "gpt"))
    if args.decoders is None:
        args.decoders = list(config.OPENROUTER_SUITE if provider == "openrouter" else ("deepseek", "kimi", "gpt", "claude"))
    if args.models is None:
        args.models = list(config.OPENROUTER_SUITE if provider == "openrouter" else config.AXONHUB_SUITE)

    default_root = config.ROOT / args.experiment
    run_root = pathlib.Path(args.run_root or default_root)
    args.run_root = run_root
    if args.experiment == "exp3":
        checks = exp3(args)
    else:
        checks = manifest_checks(args, args.experiment)
    missing = [row for row in checks if not row[4]]
    complete = len(checks) - len(missing)
    print("%s complete %d/%d missing_or_invalid %d" %
          (args.experiment, complete, len(checks), len(missing)))
    for stage, model, carrier, path, ok in missing:
        print("MISSING %s %s %s %s" % (stage, model, carrier, path))
    payload = {
        "experiment": args.experiment,
        "run_root": str(run_root),
        "expected": len(checks),
        "complete": complete,
        "missing_or_invalid": len(missing),
        "complete_rate": complete / len(checks) if checks else None,
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 2 if args.strict and missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
