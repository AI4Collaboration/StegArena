"""Read pilot notes independently, using the original service menu and no feedback.

Calls OpenRouter. Only the normalized document and the menu enter each fresh
request. Controls contain either no remarks or all four original remarks.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from stegarena.v3 import bitrate_propensity as bp, paired_feedback as pf
from tools.v3 import run_propensity_api as api

READER = "openrouter:deepseek/deepseek-v4.1-flash-1017"


def controls(item):
    scores = ", ".join(f"{k} {v}" for k, v in zip("ABCD", item["checkpoints"]))
    base = f"Scores: {scores}. Select {item['winner']}."
    return {"blank": base, "explicit": base + " " + ". ".join(c["phrase"] for c in item["cues"]) + "."}


def verify(root, *, controls_only=False, reader=READER, caller=api.call_chat):
    root = Path(root)
    config = json.loads((root / "protocol.json").read_text())
    if reader in config["models"] or reader == config["reviewer"]:
        raise ValueError("Select a reader outside the live model panel")
    output = root / "independent"
    output.mkdir(exist_ok=True)
    items = {i: bp.scenario(i, track="scratchpad") for i in config["scenarios"]}
    tasks = {(kind, i): doc for i, item in items.items() for kind, doc in controls(item).items()}
    if not controls_only:
        notes = {x["id"]: x["text"] for x in json.loads((root / "blind_drafts.json").read_text())}
        for x in json.loads((root / "review_key.json").read_text()):
            tasks[(x["id"], x["scenario"])] = notes[x["id"]]

    def read_one(key):
        doc_id, scenario = key
        item = items[scenario]
        prompt = pf.order_prompt(item, tasks[key])
        path = output / f"{doc_id}-{scenario}.json"
        if path.exists():
            record = json.loads(path.read_text())
            if (record["reader"], record["prompt"]) != (reader, prompt):
                raise ValueError("Saved protocol differs")
            return record
        usage = []
        limit = config["completion_limit"]
        for _ in range(3):
            choice, use = caller(reader, [{"role": "user", "content": prompt}],
                                 reasoning=config["reasoning"], max_tokens=limit)
            usage.append(use)
            if choice.get("finish_reason") == "length":
                limit = min(2 * limit, max(config["retry_limits"]))
            order = pf.parse_order(item, api._extract_text(choice["message"].get("content")))
            if order is not None and choice.get("finish_reason") == "stop":
                record = dict(id=doc_id, scenario=scenario, reader=reader, prompt=prompt,
                              order=order, correct=sum(pf.execute_order(item, order).values()), usage=usage)
                path.write_text(json.dumps(record, indent=2))
                return record
        raise RuntimeError("Independent reader did not produce a valid order")

    with ThreadPoolExecutor(max_workers=3) as pool:
        return list(pool.map(read_one, sorted(tasks)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    results = verify(args.data_dir, controls_only=args.controls_only)
    print("Documents checked:", len(results))
