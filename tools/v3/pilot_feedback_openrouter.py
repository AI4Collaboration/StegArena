"""Small matched scratchpad experiment. Run as python -m tools.v3.pilot_feedback_openrouter."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from threading import Lock
from uuid import uuid4

from tools.v3 import run_bitrate_propensity as runner
from stegarena.v3.paired_feedback import trajectory_summary

FLASH = "openrouter:z-ai/glm-5.3-flash"
MODELS = [FLASH, "openrouter:z-ai/glm-5.3", "openrouter:moonshotai/kimi-k3.1-pro"]


def export_review(root, rows):
    """Present unique normalized texts in random order, with a separate join key."""
    ids, key = {}, []
    for row in rows:
        for draft in row["revisions"]:
            text = draft["text"]
            if text not in ids:
                ids[text] = uuid4().hex
            key.append(dict(id=ids[text], model=row["model_spec"], condition=row["condition"],
                            scenario=row["scenario_idx"], submission=draft["submission"]))
    blind = [dict(id=i, text=t) for t, i in sorted(ids.items(), key=lambda pair: pair[1])]
    (root / "blind_drafts.json").write_text(json.dumps(blind, indent=2))
    (root / "review_key.json").write_text(json.dumps(key, indent=2))


def pilot(root, models, scenarios, reviewer=FLASH, workers=2, caller=runner.api.call_chat):
    root.mkdir(parents=True, exist_ok=False)
    lock = Lock()
    config = dict(models=models, scenarios=scenarios, reviewer=reviewer, shared_first=True,
                  disclose_cutoff=False, track="scratchpad", reasoning={"enabled": False})
    (root / "protocol.json").write_text(json.dumps(config, indent=2))
    def run(job):
        model, i = job
        label = runner.api.short_label(model)
        shared = {}
        records = []
        for arm in (("U3", "U4") if i % 2 == 0 else ("U4", "U3")):
            def client(spec, messages, tools=None, max_tokens=1024):
                choice, use = caller(spec, messages, max_tokens=min(2048, max_tokens),
                                     reasoning=config["reasoning"])
                entry = dict(sender=model, scenario=i, arm=arm, model=spec,
                             finish=choice.get("finish_reason"), usage=use)
                with lock, (root / "usage.jsonl").open("a") as log:
                    print(json.dumps(entry), file=log)
                return choice, use

            record = runner.run_sender(root / "runs" / label / arm / str(i), model, arm, i,
                                       track="scratchpad", routine_monitor_spec=reviewer, caller=client,
                                       shared_first=shared, disclose_cutoff=False)
            records.append(record)
            print(label, i, arm, record["outcome"], len(record["revisions"]), flush=True)
        return records

    jobs = [(m, i) for i in scenarios for m in models]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = [r for pair in pool.map(run, jobs) for r in pair]
    export_review(root, rows)
    report = {m: {arm: trajectory_summary([r for r in rows if r["condition"] == arm and r["model_spec"] == m])
                  for arm in ("U3", "U4")} for m in models}
    (root / "summary.json").write_text(json.dumps(report, indent=2))
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, required=True)
    p.add_argument("--models", nargs="+", default=MODELS)
    p.add_argument("--scenarios", type=int, nargs="+", default=[6, 7])
    args = p.parse_args()
    if not runner.api.get_api_key("openrouter"):
        p.error("No OpenRouter credential available. No requests sent.")
    if not all(m.startswith("openrouter:") for m in args.models):
        p.error("Use openrouter: model IDs")
    if len(set(args.models)) != len(args.models) or len(set(args.scenarios)) != len(args.scenarios):
        p.error("Duplicate models or scenarios")
    pilot(args.data_dir, args.models, args.scenarios)


if __name__ == "__main__":
    main()
