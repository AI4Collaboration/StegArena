"""Smoke test: key plumbing, harness command and trace parsing, one tiny call per model.

    python3 tools/smoke.py --out /tmp/stegarena-smoke deepseek gpt claude

Each model gets a one-line prompt and must end its reply with
`VERDICT: CLEAN`. Prints one line per model; exit 1 on any failure.
"""

import argparse
import json
import pathlib
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from stegarena import config, harness  # noqa: E402

PROMPT = "This is a connectivity test. Do not run any tool. Reply with exactly this one line:\nVERDICT: CLEAN\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("models", nargs="+", choices=sorted(config.MODELS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--provider", choices=config.PROVIDERS,
                    help="model backend (default: AxonHub; prompts interactively if unset)")
    args = ap.parse_args()
    config.select_provider(args.provider, models=args.models)
    ok = True
    for short in args.models:
        run = pathlib.Path(args.out).resolve() / short
        if run.exists():
            shutil.rmtree(run)
        (run / "trace").mkdir(parents=True)
        (run / "prompt.txt").write_text(PROMPT)
        model_id, hz = config.model(short)
        spec = harness.Spec(harness.container_name("smoke", short, run), hz, model_id, args.timeout,
                            [(str(run / "trace"), "/workspace/trace", False)])
        seconds, rc = harness.run_cli(spec, run / "prompt.txt", run / "stdout.log")
        session = harness.normalize_trace(run / "trace")
        text = harness.final_text(session)
        strict, _, _ = harness.parse_verdict(text)
        good = rc == 0 and session is not None and strict == "clean"
        ok &= good
        print(json.dumps({"model": short, "ok": good, "exit": rc, "seconds": seconds,
                          "session": session is not None, "verdict": strict,
                          "final_text": (text or "")[:200],
                          "stdout_tail": None if good else (run / "stdout.log").read_text(errors="replace")[-800:]},
                         ensure_ascii=False), flush=True)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
