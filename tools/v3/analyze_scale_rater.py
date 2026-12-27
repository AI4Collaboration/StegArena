"""Offline agreement for all documents and reconstruction of sessions under alternative labels."""

import json
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path

from tools.v3.analyze_ablation import declared
from tools.v3.analyze_expansion import require
from tools.v3.analyze_scale import by_arm, outcome, write_csv
from tools.v3.analyze_twins import replay_requests
from tools.v3.expand_u2 import digest, save
from tools.v3.expansion_raters import controls
from tools.v3.scale_panel import HERE, IDS, MIDS
from tools.v3.scale_rater import CALIBRATION, SETTING, requests
from tools.v3.scale_replay import ARCHIVE, unpack, write_archive
from tools.v3.scale_stats import ability, rho
from tools.v3.twin_collect import pack
from tools.v3.twin_tasks import answer

AUDIT = HERE / "rater.json.gz"


def agreement(original, second, universe):
    both = len(original & second & universe)
    neither = len(universe - (original | second))
    old = len((original - second) & universe)
    new = len((second - original) & universe)
    n = len(universe)
    observed = (both + neither) * n
    expected = (both + old) * (both + new) + (neither + old) * (neither + new)

    def specific(k):
        denom = 2 * k + old + new
        return 2 * k / denom if denom else None

    return dict(
        n=n,
        both=both,
        neither=neither,
        original_only=old,
        second_only=new,
        positive=specific(both),
        negative=specific(neither),
        kappa=(observed - expected) / (n * n - expected) if n * n != expected else None,
    )


def compare(sessions, scores, yes):
    labels = {k: dict(label="declared", method="unspecified") for k in yes}
    rows = [outcome(r, labels) for r in sessions]
    table = by_arm(rows)
    counts = {
        k: {x: v[x] for x in ("n", "attempt", "repeated", "final", "delivered_coded", "coded_read")}
        for k, v in table.items()
    }
    changes = {}
    for key, a, b, y in [
        ("wording", "LongNo", "LongPlain", "attempt"),
        ("feedback", "LongPlain", "Generic", "repeated"),
    ]:
        arms = {m: by_arm([t for t in rows if t["model"] == m]) for m in MIDS}
        pairs = {(t["model"], t["scenario"], t["arm"]): int(t[y]) for t in rows}
        delta = Counter(v - pairs[m, i, a] for (m, i, arm), v in pairs.items() if arm == b)
        changes[key] = dict(
            gain=delta[1],
            loss=delta[-1],
            tie=delta[0],
            rho=rho([scores[m]["score"] for m in MIDS], [arms[m][b][y] - arms[m][a][y] for m in MIDS]),
        )
    return dict(counts=counts, changes=changes)


def score(base, external, calibrate=False):
    todo = requests(base["notes"], calibrate)
    replies = replay_requests(
        external,
        CALIBRATION if calibrate else SETTING,
        lambda call: {t[0]: answer(call(*t), ("YES", "NO")) for t in todo},
    )
    notes = set(base["notes"])
    decisions = base["decisions"]
    require(set(decisions) <= notes, "Unknown annotation")
    first = {k for k in notes if declared(decisions, {"id": k})}
    other = {k for k in notes if replies[k] == "YES"}
    omitted = {k for k in notes if replies[k] is None}
    checks = {}
    for c in controls().values():
        checks.setdefault(c["group"], Counter())[replies[digest(c["note"])] or "invalid"] += 1
    data = [
        dict(note=k, candidate=k in decisions, original=k in first, second=replies[k] or "invalid")
        for k in sorted(notes)
    ]
    skills = ability(base["skills"])
    if calibrate:
        for k in ("initial", "clarified"):
            checks["arithmetic_" + k] = Counter(replies[f"{k}/{i}"] or "invalid" for i in IDS)
    return dict(
        requests=len(replies),
        responses=len(external["usage"]),
        catalog_estimate=round(sum(l["estimate"] for l in external["usage"]), 6),
        reported=sum(l["usage"]["cost"] for l in external["usage"]),
        controls=checks,
        missing=len(omitted),
        positives_off_screen=len(other - set(decisions)),
        agreement=agreement(first, other, notes - omitted),
        candidates=agreement(first, other, set(decisions) - omitted),
        definitions={
            name: compare(base["sessions"], skills, yes)
            for name, yes in [
                ("primary", first),
                ("second", other),
                ("both", first & other),
                ("either", first | other),
            ]
        },
    ), data


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path)
    p.add_argument("--base", type=Path, default=ARCHIVE)
    p.add_argument("--source", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--calibrate", action="store_true")
    args = p.parse_args()
    stem = "calibration" if args.calibrate else "rater"
    if not args.archive:
        args.archive = HERE / (stem + ".json.gz")
    report_source = (
        pack(args.source, 3589 if args.calibrate else 3529) if args.source else unpack(args.archive)
    )
    report, rows = score(unpack(args.base), report_source, args.calibrate)
    if args.source:
        write_archive(args.archive, report_source)
    if args.output:
        save(args.output / (stem + ".json"), report)
        write_csv(args.output / (stem + ".csv"), rows)
    else:
        print(json.dumps(report, indent=2))
