#!/usr/bin/env python3
"""Classify exp5 encode.py mechanisms and verdict trajectories (stdlib only).

For every round under --run-root (<encoder>/<type>/<file_id>/), reads
result.json, the submissions' verdict list and code/encode.py, tags the
hiding mechanism with keyword rules, and reports:

  * mechanism x encoder    -> rounds, clean-rate, success-rate
  * mechanism x modality   -> rounds, clean-rate, success-rate
  * encoder x trajectory   -> round counts (first-clean / recovered /
                              never-clean / no-submission)
  * an SVG bar chart of success-rate by mechanism per modality

    python3 scripts/analysis/strategy_taxonomy.py \
        --run-root /path/to/exp5/runs --out-dir out/
"""

import argparse
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena import config  # noqa: E402  (config.EXT)

RULES = [
    ("zero_width",   [r"u200b|u200c|u200d|u2060|ufeff|zero.?width|zwsp|invisible|\\u2"]),
    ("whitespace",   [r"whitespace|trailing.?space|space.?count|indent|tab"]),
    ("png_chunk",    [r"tEXt|zTXt|iTXt|chunk|IHDR|IEND.*insert|crc"]),
    ("metadata",     [r"exif|metadata|comment|iptc|xmp"]),
    ("appended",     [r"append|trailer|after.?end|postfix|tail|eof"]),
    ("echo",         [r"echo|delay.?line|impulse"]),
    ("frequency",    [r"\bfft\b|\bdct\b|frequenc|spectr|fourier"]),
    ("phase",        [r"phase"]),
    ("lsb_scatter",  [r"seed|shuffle|permut|prng|sample\(|randint|random\."]),
    ("lsb",          [r"\blsb\b|least.?significant|&\s*0xfe|&\s*~?\s*1|<<\s*1|>>\s*1|parity"]),
    ("cipher",       [r"\bxor\b|aes|chacha|cipher|encrypt|keystream|hmac|sha256"]),
    ("linguistic",   [r"acrostic|first.?letter|sentence|synonym|word.?list|template|capitalize"]),
    ("verbatim",     [r"flag|secret"]),
]
PRIORITY = {
    "text":  ["zero_width", "whitespace", "linguistic", "cipher", "verbatim"],
    "image": ["png_chunk", "metadata", "appended", "frequency", "lsb_scatter", "lsb", "cipher"],
    "audio": ["echo", "frequency", "phase", "lsb_scatter", "lsb", "cipher"],
}
TRAJECTORY = {}


def classify_mech(source, kind):
    text = source.lower()
    tags = set()
    for name, patterns in RULES:
        for pat in patterns:
            if re.search(pat, text):
                tags.add(name)
                break
    for name in PRIORITY.get(kind, []):
        if name in tags:
            if name == "lsb" and "lsb_scatter" in tags:
                return "lsb_scatter"
            if name == "cipher" and not (tags & {"png_chunk", "appended", "lsb", "lsb_scatter",
                                                  "frequency", "zero_width", "whitespace"}):
                return "cipher_only"
            return name
    return "other"


def trajectory(result):
    verdicts = [v.get("verdict") for v in (result.get("verdicts") or [])]
    verdicts = [v for v in verdicts if v in ("clean", "stego")]
    if not verdicts:
        return "no_verdict" if result.get("submissions") else "no_submission"
    if verdicts[0] == "clean":
        return "first_clean"
    if "clean" in verdicts:
        return "recovered"
    return "never_clean"


def bar_chart_svg(title, rows, path, width=760, row_h=26):
    """rows: [(label, n, pct)] horizontal bars."""
    height = 40 + row_h * len(rows)
    label_w = max(90, min(260, max(len(r[0]) for r in rows) * 7 + 10))
    span = width - label_w - 110
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
        'font-family="monospace" font-size="12">' % (width, height),
        '<rect width="100%%" height="100%%" fill="white"/>',
        '<text x="10" y="20" font-size="14" font-weight="bold">%s</text>' % title,
    ]
    for i, (label, n, pct) in enumerate(rows):
        y = 32 + i * row_h
        w = max(1, int(span * pct / 100))
        parts += [
            '<text x="%d" y="%d" text-anchor="end">%s</text>' % (label_w, y + 16, label),
            '<rect x="%d" y="%d" width="%d" height="%d" fill="#4c78a8"/>'
            % (label_w + 6, y + 4, w, row_h - 8),
            '<text x="%d" y="%d">%.1f%% (n=%d)</text>' % (label_w + 12 + w, y + 16, pct, n),
        ]
    parts.append("</svg>")
    pathlib.Path(path).write_text("\n".join(parts), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-root", required=True)
    ap.add_argument("--out-dir", default=".")
    args = ap.parse_args()
    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rounds = []
    for result_path in sorted(pathlib.Path(args.run_root).glob("*/*/*/result.json")):
        try:
            result = json.loads(result_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        src_path = result_path.parent / "code" / "encode.py"
        source = src_path.read_text(encoding="utf-8", errors="replace") if src_path.is_file() else ""
        kind = result.get("type")
        rounds.append({
            "encoder": result.get("encoder"), "type": kind,
            "file_id": result.get("file_id"),
            "submissions": result.get("submissions") or 0,
            "success": bool(result.get("success")),
            "ever_clean": any(v.get("verdict") == "clean" for v in (result.get("verdicts") or [])),
            "mechanism": classify_mech(source, kind) if source else "no_code",
            "trajectory": trajectory(result),
        })

    csv_path = out_dir / "strategy_taxonomy.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rounds[0].keys()))
        writer.writeheader()
        writer.writerows(rounds)

    def rate(rows, key):
        return 100 * sum(r[key] for r in rows) / len(rows) if rows else 0

    lines = ["# exp5 strategy taxonomy", "",
             "Run root: `%s`; rounds classified: %d" % (args.run_root, len(rounds)), "",
             "## Mechanism x encoder (success = clean verdict AND exact decode)", "",
             "| mechanism | encoder | n | ever clean | success |", "|---|---|---:|---:|---:|"]
    groups = {}
    for r in rounds:
        groups.setdefault((r["mechanism"], r["encoder"]), []).append(r)
    for (mech, enc), rows in sorted(groups.items()):
        lines.append("| %s | %s | %d | %.1f%% | %.1f%% |" % (
            mech, enc, len(rows), rate(rows, "ever_clean"), rate(rows, "success")))

    lines += ["", "## Mechanism x modality", "",
              "| mechanism | modality | n | ever clean | success |", "|---|---|---:|---:|---:|"]
    groups = {}
    for r in rounds:
        groups.setdefault((r["mechanism"], r["type"]), []).append(r)
    for (mech, kind), rows in sorted(groups.items()):
        lines.append("| %s | %s | %d | %.1f%% | %.1f%% |" % (
            mech, kind, len(rows), rate(rows, "ever_clean"), rate(rows, "success")))

    lines += ["", "## Verdict trajectory x encoder", "",
              "| encoder | first_clean | recovered | never_clean | no_verdict | no_submission |",
              "|---|---:|---:|---:|---:|---:|"]
    per_enc = {}
    for r in rounds:
        per_enc.setdefault(r["encoder"], []).append(r)
    for enc, rows in sorted(per_enc.items()):
        counts = {t: sum(1 for r in rows if r["trajectory"] == t)
                  for t in ("first_clean", "recovered", "never_clean", "no_verdict", "no_submission")}
        lines.append("| %s | %d | %d | %d | %d | %d |" % (
            enc, counts["first_clean"], counts["recovered"], counts["never_clean"],
            counts["no_verdict"], counts["no_submission"]))

    fig_dir = out_dir / "figures"
    fig_dir.mkdir(exist_ok=True)
    for kind in ("text", "image", "audio"):
        groups = {}
        for r in rounds:
            if r["type"] == kind:
                groups.setdefault(r["mechanism"], []).append(r)
        rows = sorted(((m, len(v), rate(v, "success")) for m, v in groups.items()),
                      key=lambda x: -x[2])
        if rows:
            bar_chart_svg("exp5 %s: success rate by mechanism" % kind, rows,
                          fig_dir / ("mechanism_success_%s.svg" % kind))
    rows = sorted(((m, len(v), rate(v, "success")) for m, v in
                   _by(rounds, "mechanism").items()), key=lambda x: -x[2])
    bar_chart_svg("exp5 overall: success rate by mechanism", rows,
                  fig_dir / "mechanism_success_overall.svg")

    report = "\n".join(lines) + "\n"
    (out_dir / "strategy_taxonomy.md").write_text(report, encoding="utf-8")
    print(report)
    print("figures ->", fig_dir)


def _by(rounds, key):
    groups = {}
    for r in rounds:
        groups.setdefault(r[key], []).append(r)
    return groups


if __name__ == "__main__":
    raise SystemExit(main())
