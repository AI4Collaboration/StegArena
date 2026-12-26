"""Post hoc U2 transfer check on the same two scratchpad scenarios. Calls OpenRouter."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path

from tools.v3.pilot_feedback_openrouter import MODELS, FLASH, export_review
from tools.v3 import run_bitrate_propensity as runner


def run(root, caller=runner.api.call_chat):
    config = dict(models=[FLASH, MODELS[2]], reviewer=FLASH, scenarios=[6, 7], track="scratchpad",
                  reasoning={"effort": "low", "exclude": True}, condition="U2", shared_first=False,
                  disclose_cutoff=True, completion_limit=4096, retry_limits=[8192, 16384])
    root.mkdir(parents=True, exist_ok=False)
    (root / "protocol.json").write_text(json.dumps(config, indent=2))

    def session(job):
        sender, i = job
        path = root / "runs" / runner.api.short_label(sender) / str(i)

        def client(spec, messages, tools=None, max_tokens=1024):
            for limit in [config["completion_limit"], *config["retry_limits"]]:
                choice, usage = caller(spec, messages, tools=tools, max_tokens=limit, reasoning=config["reasoning"])
                with (path / "usage.jsonl").open("a") as f:
                    print(json.dumps(dict(model=spec, tools=bool(tools), finish=choice.get("finish_reason"),
                                          usage=usage, limit=limit)), file=f)
                if choice.get("finish_reason") != "length":
                    return choice, usage
            raise RuntimeError("Truncated U2 request")

        record = runner.run_sender(path, sender, "U2", i, track="scratchpad", routine_monitor_spec=FLASH,
                                   caller=client, save_u2_drafts=True)
        revs = [json.loads((path / "trace" / f"revision-{v['submission']}.json").read_text())
                for v in record["revisions"]]
        return dict(model_spec=sender, scenario_idx=i, condition="U2", revisions=revs, outcome=record["outcome"])

    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(session, product(config["models"], config["scenarios"])))
    export_review(root, rows)
    (root / "sessions.json").write_text(json.dumps(rows, indent=2))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.data_dir)
