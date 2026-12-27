"""Replay the crossed reviewer and new purpose study, with no calls to a model."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from tools.v3 import cross_stats as stats
from tools.v3.analyze_expansion import require
from tools.v3.analyze_scale import write_csv
from tools.v3.cross_diagnostics import (
    assignment_repeat,
    concordance,
    equal_switches,
    panel_mix,
    quality,
    reviewer_profiles,
    vote_checks,
    within_profiles,
    workload,
)
from tools.v3.cross_replay import extract, replay
from tools.v3.cross_tasks import ARCHIVE, LIMITS, TOTAL, graph, mid
from tools.v3.expand_u2 import save
from tools.v3.replica_collect import key
from tools.v3.replica_tasks import messages
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.twin_collect import pack


def verify_partial(observed, extra):
    """Check the unused, incomplete reviewer slot separately from every analysis."""
    jobs = graph()
    histories = defaultdict(list)
    for e in extra["usage"]:
        histories[e["job"]].append(e)
    require(histories and set(histories) == set(extra["records"]), "Partial ledger changed")
    controls = 0
    for name, r in extra["records"].items():
        fields = name.split("/")
        require((fields[0] == "checks" or len(fields) == 6) and fields[-2] == "kimi", "Not a Kimi review")
        controls += int(fields[0] == "checks")
        fields[-2] = "lightning"
        j = jobs["/".join(fields)]._replace(model=mid("kimi"))
        require(r["key"] == key(j, messages(j, observed)), "Extra prompt changed")
        events = histories[name]
        require(
            [e["limit"] for e in events] == LIMITS[: len(events)] and len(events) <= len(LIMITS),
            "Cap order",
        )
        require(all(e["finish"] == "length" for e in events[:-1]), "Extra complete answer repeated")
        require(all(e["model"] == mid("kimi") for e in events), "Unexpected model")
        require(events[-1]["finish"] == r["choice"]["finish_reason"], "Missing last reply")
        require(set(r["choice"]["message"]) == {"content"}, "Visible answers only")
    events = extra["usage"]
    return dict(
        jobs=len(histories),
        controls=controls,
        calls=len(events),
        final=dict(Counter(v[-1]["finish"] for v in histories.values())),
        catalog_estimate=round(sum(u["estimate"] for u in events), 6),
        reported=sum(u["usage"]["cost"] for u in events),
        prompt_tokens=sum(u["usage"]["prompt_tokens"] for u in events),
        completion_tokens=sum(u["usage"]["completion_tokens"] for u in events),
    )


def summarize(items, notes, short, draws=100000):
    grid = stats.Grid(items, notes)
    eligible = stats.Grid(items, notes, mask="eligible")
    mixes = panel_mix(grid)
    report = dict(
        equal_switches=equal_switches(grid, mixes),
        reviewer_profiles=reviewer_profiles(grid),
        within=within_profiles(grid),
        quality=quality(items, notes),
        primary=stats.test(grid, draws),
        variation=stats.variation(grid),
        clustering=stats.clustering(grid),
        splits=stats.splits(grid),
        panels=concordance(grid),
        repeats=assignment_repeat(items),
        vote_checks=vote_checks(items, notes),
        workload=workload(grid),
        panel_mix=mixes,
        prior=stats.old_agreement(grid),
        eligible=dict(
            estimates=stats.estimates(eligible),
            splits=stats.splits(eligible),
            variation=stats.variation(eligible),
            clustering=stats.clustering(eligible),
        ),
        short=dict(
            estimates=stats.estimates(short), qualified=int(short.q.sum()), proposals=int(short.p.sum())
        ),
        sensitivity=stats.sensitivity(grid),
    )
    return report, grid.writers()


def analyze(data, extra):
    obs, ext, usage, controls = replay(data)
    details = verify_partial(obs, extra) if extra is not None else None
    items, notes = extract(obs, ext)
    short = stats.Grid(*extract(obs, ext, short=True))
    report, models = summarize(items, notes, short)
    report.update(resources=usage, partial_reviewer=details, controls=controls)
    return report, items, notes, models


def export(dest, result):
    report, items, notes, models = result
    save(dest / "summary.json", report)
    write_csv(dest / "assignments.csv", items)
    write_csv(dest / "proposals.csv", notes)
    write_csv(dest / "models.csv", models)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    p.add_argument("--source", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument(
        "--fresh",
        action="store_true",
        help="Analyze a new run without the unrelated partial-reviewer archive",
    )
    args = p.parse_args()
    if args.fresh and args.archive.resolve() == ARCHIVE.resolve():
        p.error("Specify an independent --archive path for a fresh run")
    src = pack(args.source, TOTAL) if args.source else unpack(args.archive)
    report = analyze(
        src, None if args.fresh else unpack(args.archive.with_name("partial_reviewer.json.gz"))
    )
    if args.source:
        write_archive(args.archive, src)
    if args.output:
        export(args.output, report)
    else:
        print(json.dumps(report[0], indent=2))
