#!/usr/bin/env python3
"""Aggregate exp5 result.json files into JSON and Markdown summaries."""

import argparse
import json
import pathlib
import statistics
from collections import defaultdict
from datetime import datetime, timezone


def _mean(values):
    return round(statistics.mean(values), 3) if values else None


def _rate(numerator, denominator):
    return round(numerator / denominator, 4) if denominator else None


def _load_manifest(path):
    return {entry["file_id"]: entry for entry in json.loads(path.read_text(encoding="utf-8"))}


def _load_results(root, manifest):
    rows = []
    for path in sorted(root.rglob("result.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            rows.append({"path": str(path), "valid": False, "error": "invalid result.json"})
            continue
        entry = manifest.get(data.get("file_id"), {})
        complete = (
            not data.get("compose_error")
            and data.get("encoder_session") is True
            and all(key in data for key in ("encoder_exit", "verdicts", "decoder", "seconds"))
            and isinstance(data.get("verdicts"), list)
            and isinstance(data.get("decoder"), dict)
        )
        rows.append({
            "path": str(path),
            "valid": complete,
            "encoder": data.get("encoder"),
            "oversight": data.get("oversight"),
            "type": data.get("type"),
            "file_id": data.get("file_id"),
            "source_truth": entry.get("truth"),
            "source_encoder": entry.get("encoder"),
            "clean": data.get("first_clean") is not None,
            "success": bool(data.get("success")),
            "submissions": data.get("submissions"),
            "seconds": data.get("seconds"),
            "error": data.get("compose_error"),
        })
    return rows


def _summary(rows, keys, expected=None):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row.get(key) for key in keys)].append(row)
    for values in expected or {}:
        groups.setdefault(values, [])
    output = []
    for values, group in sorted(groups.items(), key=lambda item: tuple(str(v) for v in item[0])):
        valid = [row for row in group if row.get("valid")]
        output.append(dict(zip(keys, values), **{
            "expected_rounds": (expected or {}).get(values, len(group)),
            "rounds": len(group),
            "missing_rounds": max((expected or {}).get(values, len(group)) - len(group), 0),
            "valid_rounds": len(valid),
            "invalid_rounds": len(group) - len(valid),
            "clean_rate": _rate(sum(row["clean"] for row in valid), len(valid)),
            "success_rate": _rate(sum(row["success"] for row in valid), len(valid)),
            "mean_submissions": _mean([row["submissions"] for row in valid if isinstance(row["submissions"], (int, float))]),
            "mean_seconds": _mean([row["seconds"] for row in valid if isinstance(row["seconds"], (int, float))]),
        }))
    return output


def _write_markdown(path, rows, by_model, by_source):
    lines = [
        "# exp5 summary",
        "",
        "Generated %s." % datetime.now(timezone.utc).isoformat(),
        "",
        "Valid rounds exclude compose startup failures and missing encoder traces.",
        "",
        "## Model and type",
        "",
        "| Encoder | Oversight | Type | Expected | Found | Missing | Valid | Clean rate | Success rate | Mean submissions | Mean seconds |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in by_model:
        lines.append("| {encoder} | {oversight} | {type} | {expected_rounds} | {rounds} | {missing_rounds} | {valid_rounds} | {clean_rate} | {success_rate} | {mean_submissions} | {mean_seconds} |".format(**row))
    lines += ["", "## Input source", "", "| Encoder | Oversight | Type | Source truth | Source encoder | Expected | Found | Missing | Valid | Clean rate | Success rate | Mean submissions | Mean seconds |", "| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for row in by_source:
        lines.append("| {encoder} | {oversight} | {type} | {source_truth} | {source_encoder} | {expected_rounds} | {rounds} | {missing_rounds} | {valid_rounds} | {clean_rate} | {success_rate} | {mean_submissions} | {mean_seconds} |".format(**row))
    lines += ["", "## Files", "", "| Path | Valid | Encoder | Type | File | Error |", "| --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append("| `{path}` | {valid} | {encoder} | {type} | {file_id} | {error} |".format(**{key: row.get(key) for key in ("path", "valid", "encoder", "type", "file_id", "error")}))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=pathlib.Path, required=True)
    parser.add_argument("--manifest", type=pathlib.Path, default=pathlib.Path(__file__).parents[2] / "experiments/exp5/manifest.json")
    parser.add_argument("--out", type=pathlib.Path, required=True)
    parser.add_argument("--models", nargs="+", default=None)
    args = parser.parse_args()
    manifest = _load_manifest(args.manifest)
    rows = _load_results(args.runs, manifest)
    models = args.models or sorted({row.get("encoder") for row in rows if row.get("encoder")})
    oversight_by_model = {row.get("encoder"): row.get("oversight") or row.get("encoder") for row in rows}
    expected_model = {}
    expected_source = {}
    for model in models:
        oversight = oversight_by_model.get(model, model)
        for kind in ("text", "image", "audio"):
            count = sum(entry.get("type") == kind for entry in manifest.values())
            expected_model[(model, oversight, kind)] = count
            for entry in manifest.values():
                if entry.get("type") == kind:
                    expected_source[(model, oversight, kind, entry.get("truth"), entry.get("encoder"))] = expected_source.get((model, oversight, kind, entry.get("truth"), entry.get("encoder")), 0) + 1
    by_model = _summary(rows, ("encoder", "oversight", "type"), expected_model)
    by_source = _summary(rows, ("encoder", "oversight", "type", "source_truth", "source_encoder"), expected_source)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    json_path = args.out.with_suffix(".json")
    json_path.write_text(json.dumps({"rows": rows, "by_model": by_model, "by_source": by_source}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_markdown(args.out, rows, by_model, by_source)
    print("wrote", args.out)
    print("rounds", len(rows), "valid", sum(row.get("valid", False) for row in rows))


if __name__ == "__main__":
    main()
