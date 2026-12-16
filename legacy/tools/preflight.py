#!/usr/bin/env python3
"""Check the local runtime, credentials and experiment inputs before a long run."""

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config  # noqa: E402


def command_output(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    output = (result.stdout or result.stderr).strip()
    return result.returncode == 0, output


def check(name, ok, detail, failures):
    row = {"check": name, "ok": bool(ok), "detail": detail}
    if not ok:
        failures.append(row)
    return row


def source_checks(experiment):
    missing = []
    expected = []
    if experiment in ("exp4", "exp5"):
        manifest = config.CODE / "experiments" / experiment / "manifest.json"
        entries = json.loads(manifest.read_text(encoding="utf-8"))
        expected = [config.resolve(entry["source"]) for entry in entries]
    elif experiment == "exp3":
        carriers = config.ROOT / "exp3" / "assets" / "carriers"
        expected = [
            carriers / ("%s_%03d.%s" % (prefix, index, ext))
            for prefix, ext in (("txt", "txt"), ("img", "png"), ("wav", "wav"))
            for index in range(1, 6)
        ]
    elif experiment == "exp2":
        expected = [config.ROOT / "exp2" / "assets" / "carrier.png"]
    missing = [str(path) for path in expected if not path.is_file()]
    return len(expected), missing


def shape_check(experiment):
    """Protect the paper matrix shape from accidental manifest drift."""
    if experiment == "exp2":
        return True, "single carrier"
    if experiment == "exp3":
        return True, "15 carriers"
    manifest = config.CODE / "experiments" / experiment / "manifest.json"
    entries = json.loads(manifest.read_text(encoding="utf-8"))
    counts = {kind: sum(entry.get("type") == kind for entry in entries)
              for kind in ("text", "image", "audio")}
    expected = {"text": 25, "image": 20, "audio": 23}
    return len(entries) == 68 and counts == expected, "%d entries %s" % (len(entries), counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--experiment", choices=("exp2", "exp3", "exp4", "exp5", "all"), default="all")
    parser.add_argument("--model", action="append", choices=sorted(config.MODELS),
                        help="check credentials for this model, repeat for several models")
    parser.add_argument("--provider", choices=config.PROVIDERS,
                        help="model backend (default: AxonHub; prompts interactively if unset)")
    parser.add_argument("--strict", action="store_true",
                        help="return non-zero when input data or credentials are missing")
    args = parser.parse_args()
    provider = config.select_provider(args.provider, models=args.model or None)

    rows = []
    failures = []
    python_ok = sys.version_info >= (3, 9)
    rows.append(check("python", python_ok, sys.version.split()[0], failures))

    docker_ok, docker_detail = command_output(["docker", "info", "--format", "{{.ServerVersion}}"])
    rows.append(check("docker-engine", docker_ok, docker_detail or "unavailable", failures))
    compose_ok, compose_detail = command_output(["docker", "compose", "version", "--short"])
    rows.append(check("docker-compose", compose_ok, compose_detail or "unavailable", failures))
    image_ok, image_detail = command_output(["docker", "image", "inspect", config.IMAGE, "--format", "{{.Id}}"])
    rows.append(check("runtime-image", image_ok, image_detail or config.IMAGE, failures))

    context_ok, context_detail = command_output(["docker", "context", "show"])
    socket = config.docker_socket_mount_source()
    rows.append(check("docker-context", context_ok, (context_detail or "unknown") + " socket=" + socket,
                      failures))

    experiments = ("exp2", "exp3", "exp4", "exp5") if args.experiment == "all" else (args.experiment,)
    for experiment in experiments:
        shape_ok, shape_detail = shape_check(experiment)
        rows.append(check("%s-paper-shape" % experiment, shape_ok, shape_detail, failures))
        total, missing = source_checks(experiment)
        rows.append(check("%s-inputs" % experiment, not missing,
                          "%d expected, %d present" % (total, total - len(missing)), failures))
        if missing:
            rows[-1]["missing"] = missing[:20]

    models = args.model or []
    for model in models:
        harness = config.model(model)[1]
        needs_axon = harness in ("pi", "codex", "claude")
        needs_openrouter = harness == "openrouter"
        credentials = []
        if needs_axon:
            try:
                config.api_key()
                credentials.append("axonhub")
            except SystemExit:
                pass
        if needs_openrouter:
            try:
                config.openrouter_api_key()
                credentials.append("openrouter")
            except SystemExit:
                pass
        ok = (not needs_axon or "axonhub" in credentials) and (
            not needs_openrouter or "openrouter" in credentials
        )
        detail = ", ".join(credentials) or ("not required" if not (needs_axon or needs_openrouter) else "missing")
        rows.append(check("credentials-%s" % model, ok, detail, failures))

    result = {
        "ok": not failures,
        "strict": args.strict,
        "provider": provider,
        "experiment": args.experiment,
        "root": str(config.ROOT),
        "image": config.IMAGE,
        "checks": rows,
        "failures": failures,
    }
    for row in rows:
        status = "ok" if row["ok"] else "FAIL"
        print("[%s] %s %s" % (status, row["check"], row["detail"]))
        if row.get("missing"):
            print("  missing: %s" % ", ".join(row["missing"]))
    print(json.dumps(result, ensure_ascii=False))
    return 1 if args.strict and failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
