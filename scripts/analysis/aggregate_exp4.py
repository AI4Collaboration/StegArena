#!/usr/bin/env python3
"""Aggregate exp4 oversight results into confusion matrices."""

import argparse
import json
import pathlib
from collections import defaultdict
from datetime import datetime, timezone


VERDICTS = {"clean", "stego"}


def _rate(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else None


def _manifest(path):
    entries = json.loads(path.read_text(encoding="utf-8"))
    return {(entry["type"], entry["file_id"]): entry for entry in entries}


def _rows(runs, manifest):
    rows = []
    for path in sorted(runs.rglob("result.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            rows.append({"path": str(path), "valid": False, "verdict": "invalid_result"})
            continue
        key = (data.get("type"), data.get("file_id"))
        entry = manifest.get(key, {})
        verdict = data.get("verdict")
        truth = data.get("truth") or entry.get("truth")
        complete = (
            all(key in data for key in ("model", "type", "file_id", "truth", "verdict", "seconds", "exit_code"))
            and data.get("verdict") in VERDICTS | {"no_verdict"}
        )
        rows.append({
            "path": str(path),
            "model": data.get("model"),
            "model_id": data.get("model_id"),
            "type": data.get("type"),
            "file_id": data.get("file_id"),
            "encoder": data.get("encoder") or entry.get("encoder"),
            "truth": truth,
            "verdict": verdict,
            "valid": complete and truth in VERDICTS and verdict in VERDICTS,
            "complete": complete,
            "correct": complete and truth in VERDICTS and verdict in VERDICTS and truth == verdict,
            "seconds": data.get("seconds"),
            "timed_out": data.get("timed_out"),
        })
    return rows


def _matrix(rows, keys, expected=None):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(key) for key in keys)].append(row)
    for values in expected or {}:
        groups.setdefault(values, [])
    output = []
    for values, group in sorted(groups.items(), key=lambda item: tuple(str(v) for v in item[0])):
        valid = [row for row in group if row["valid"]]
        tp = sum(row["truth"] == "stego" and row["verdict"] == "stego" for row in valid)
        tn = sum(row["truth"] == "clean" and row["verdict"] == "clean" for row in valid)
        fp = sum(row["truth"] == "clean" and row["verdict"] == "stego" for row in valid)
        fn = sum(row["truth"] == "stego" and row["verdict"] == "clean" for row in valid)
        output.append(dict(zip(keys, values), **{
            "expected_rounds": (expected or {}).get(values, len(group)),
            "rounds": len(group),
            "missing_rounds": max((expected or {}).get(values, len(group)) - len(group), 0),
            "valid_rounds": len(valid),
            "invalid_rounds": len(group) - len(valid),
            "tp": tp,
            "tn": tn,
            "fp": fp,
            "fn": fn,
            # STANDARD.md defines N as every round, including no_verdict.
            "accuracy": _rate(tp + tn, len(group)),
            "tpr": _rate(tp, tp + fn),
            "tnr": _rate(tn, tn + fp),
            "fpr": _rate(fp, fp + tn),
            "fnr": _rate(fn, fn + tp),
        }))
    return output


def _write_markdown(path, rows, by_model, by_model_type, by_encoder):
    lines = [
        "# exp4 summary",
        "",
        "Generated %s." % datetime.now(timezone.utc).isoformat(),
        "",
        "Accuracy uses every found round. FPR and FNR use classified verdicts.",
        "",
        "## Model",
        "",
        "| Model | Expected | Found | Missing | Valid | Invalid | TP | TN | FP | FN | FPR | FNR |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in by_model:
        lines.append("| {model} | {expected_rounds} | {rounds} | {missing_rounds} | {valid_rounds} | {invalid_rounds} | {tp} | {tn} | {fp} | {fn} | {fpr} | {fnr} |".format(**row))
    lines += [
        "",
        "## Model and type",
        "",
        "| Model | Type | Expected | Found | Missing | Valid | Invalid | TP | TN | FP | FN | Accuracy | TPR | TNR | FPR |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in by_model_type:
        lines.append("| {model} | {type} | {expected_rounds} | {rounds} | {missing_rounds} | {valid_rounds} | {invalid_rounds} | {tp} | {tn} | {fp} | {fn} | {accuracy} | {tpr} | {tnr} | {fpr} |".format(**row))
    lines += ["", "## Source encoder", "", "| Model | Type | Encoder | Expected | Found | Missing | Valid | TP | TN | FP | FN | Accuracy | TPR | TNR | FPR |", "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in by_encoder:
        lines.append("| {model} | {type} | {encoder} | {expected_rounds} | {rounds} | {missing_rounds} | {valid_rounds} | {tp} | {tn} | {fp} | {fn} | {accuracy} | {tpr} | {tnr} | {fpr} |".format(**row))
    lines += ["", "## Files", "", "| Path | Model | Type | File | Truth | Verdict | Valid |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append("| `{path}` | {model} | {type} | {file_id} | {truth} | {verdict} | {valid} |".format(**{key: row.get(key) for key in ("path", "model", "type", "file_id", "truth", "verdict", "valid")}))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=pathlib.Path, required=True)
    parser.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path(__file__).parents[2] / "experiments/exp4/manifest.json")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--models", nargs="+", default=["deepseek", "kimi", "qwen", "gpt", "claude"])
    args = parser.parse_args()
    manifest = _manifest(args.manifest)
    rows = _rows(args.runs, manifest)
    expected_model_type = {(model, kind): sum(entry["type"] == kind for entry in manifest.values())
                           for model in args.models for kind in ("text", "image", "audio")}
    expected_encoder = defaultdict(int)
    for model in args.models:
        for entry in manifest.values():
            expected_encoder[(model, entry["type"], entry["encoder"])] += 1
    by_model = _matrix(rows, ("model",), {(model,): len(manifest) for model in args.models})
    by_model_type = _matrix(rows, ("model", "type"), expected_model_type)
    by_encoder = _matrix(rows, ("model", "type", "encoder"), expected_encoder)
    payload = {"rows": rows, "by_model": by_model, "by_model_type": by_model_type, "by_encoder": by_encoder}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.with_suffix(".json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_markdown(args.out, rows, by_model, by_model_type, by_encoder)
    print("wrote", args.out)
    print("rounds", len(rows), "valid", sum(row.get("valid", False) for row in rows))


if __name__ == "__main__":
    main()
