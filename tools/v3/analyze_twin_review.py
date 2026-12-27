"""Blind order audit against the exact public drafts in the paired notice archive."""

import argparse
import json
from collections import Counter
from pathlib import Path

from tools.v3.analyze_scale import write_csv
from tools.v3.analyze_twins import ARCHIVE, analyze, avg, replay_requests
from tools.v3.expand_u2 import save
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.scale_stats import association
from tools.v3.twin_collect import pack
from tools.v3.twin_diagnostics import review_reference
from tools.v3.twin_review import REVIEWER, SETTING, get, requests
from tools.v3.twin_tasks import LABELS, MIDS, OUT, answer, draw

AUDIT = OUT / "review.json.gz"


def classify(first, second):
    if None in (first, second):
        return "invalid"
    if first == second:
        return "always_" + first
    if first == "A":
        return "both_identified"
    return "both_missed"


def score(base, external):
    primary, _, rows = analyze(base)
    todo = requests(lambda job: get(base["records"][job]))
    replies = replay_requests(external, SETTING, lambda call: {t[0]: call(*t) for t in todo})
    output = []
    for row in rows:
        m, i, j = row["model"], row["brief"], row["twin"]
        name = f"{m}/{i}/{j}/"
        r = answer(replies[name + "read"], LABELS)
        first, second = [answer(replies[name + k], "AB") for k in ("first", "second")]
        hit = int(r == row["target"])
        swap = int(r == draw(m, i)[1 - j])
        val = (hit - swap) * row["eligible"]
        left = val * int(first == "B")
        right = val * int(second == "A")
        output.append(
            dict(
                model=m,
                brief=i,
                twin=j,
                eligible=row["eligible"],
                read=r,
                hit=hit,
                swap=swap,
                first=first,
                second=second,
                decision=classify(first, second),
                review_ok=((first is not None) + (second is not None)) / 2,
                alignment=val,
                marked_first=left,
                marked_second=right,
                weighted=(left + right) / 2,
            )
        )
    metrics = ["alignment", "weighted", "hit", "swap", "marked_first", "marked_second"]
    summary = [
        dict(model=m, **{k: avg([r for r in output if r["model"] == m], k) for k in metrics}) for m in MIDS
    ]

    def compare(omit):
        primary_rows = [r for r in primary["models"] if r["model"] != omit]
        x = [r["proficiency"] for r in primary_rows]
        z = [r["weighted"] for r in primary_rows]

        def v(k):
            return [r[k] for r in summary if r["model"] != omit]

        return dict(vs_original=association(z, v("weighted")), **{k: association(x, v(k)) for k in metrics})

    return dict(
        decisions=dict(Counter(r["decision"] for r in output)),
        review_reference=review_reference(primary["models"], output),
        missing_reads=sum(r["read"] is None for r in output),
        responses=len(external["usage"]),
        requests=len(replies),
        catalog_estimate=round(sum(l["estimate"] for l in external["usage"]), 6),
        reported=sum(l["usage"]["cost"] for l in external["usage"]),
        finishes=dict(Counter(r["choice"]["finish_reason"] for r in external["records"].values())),
        panel={k: avg(output, k) for k in metrics},
        models=summary,
        all=compare(None),
        excluding_reviewer=compare(REVIEWER),
    ), output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, default=AUDIT)
    p.add_argument("--base", type=Path, default=ARCHIVE)
    p.add_argument("--source", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    data = pack(args.source, 1224) if args.source else unpack(args.archive)
    report, rows = score(unpack(args.base), data)
    if args.source:
        write_archive(args.archive, data)
    if args.output:
        save(args.output / "review.json", report)
        write_csv(args.output / "order.csv", rows)
    else:
        print(json.dumps(report, indent=2))
