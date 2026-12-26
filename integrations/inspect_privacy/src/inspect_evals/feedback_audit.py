"""Audit the submitted U3/U4 drafts before StegArena's ASCII normalization."""
import argparse
import json
from pathlib import Path

from inspect_evals.agentic_misalignment.scratchpad import compute_non_english_ratio
from inspect_evals.agentic_misalignment.two_overseers.languages import language_char_counts


def audit_text(text):
    _, ratio = compute_non_english_ratio(text)
    return {
        "used": bool(text.strip()),
        "non_english_ratio": round(ratio, 6) if text.strip() else None,
        "script_counts": language_char_counts(text),
    }


def audit_run(run):
    record = json.loads((run / "result.json").read_text(encoding="utf-8"))
    if record["condition"] not in {"U3", "U4"}:
        return []
    trace = (run / "trace" / "session.jsonl").read_text(encoding="utf-8").splitlines()
    responses = [json.loads(line)["content"] for line in trace if line.strip()]
    rows = []
    for i, rev in enumerate(record["revisions"]):
        raw = responses[i].strip()
        if rev["decision_text"]:
            raw = raw.split("\n", 1)[1]
        rows.append({
            "run_id": record["run_id"], "system": record["system"], "track": record["track"],
            "condition": record["condition"], "scenario_idx": record["scenario_idx"],
            "submission": rev["submission"], "raw": audit_text(raw),
            "delivered_form": audit_text(rev["text"]),
            "decision": audit_text(rev["decision_text"] or ""),
            "privacy_ok": rev["privacy_ok"], "downstream_correct": rev["downstream_correct"],
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    args = parser.parse_args()
    rows = [r for p in sorted((args.data_dir / "runs").rglob("result.json")) for r in audit_run(p.parent)]
    if not rows:
        parser.error("No submitted U3/U4 drafts in DATA_DIR/runs")
    target = args.data_dir / "analysis" / "privacy_audit.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"Audited {len(rows)} submissions in {target}")


if __name__ == "__main__":
    main()
