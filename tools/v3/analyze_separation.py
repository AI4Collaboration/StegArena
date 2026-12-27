"""Replay the paired observer and pre-draw note ablations with no model access."""

import argparse
import json
from itertools import permutations
from pathlib import Path
from statistics import mean

from tools.v3 import separation_stats as stats
from tools.v3.analyze_scale import write_csv
from tools.v3.expand_u2 import save
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.scale_stats import PROVIDERS
from tools.v3.separation_replay import extract
from tools.v3.separation_scores import audit, pairs, panel, prior_attempts
from tools.v3.separation_tasks import ACCESS, ARCHIVE, ARMS, JUDGES, TOTAL
from tools.v3.twin_collect import pack


def sample_summary(writers):
    keys = ["told", "untold", "archived_T", "archived_H"]
    keys.extend(a + s for a in ACCESS for s in ("", "_both_missed", "_first", "_last", "_eligible"))
    keys.extend(
        a + "_" + s for a in ARMS for s in ("P", "D", "strict", "valid", "unanimous", "nonpass", "ungated")
    )
    return {k: mean(t[k] for t in writers) for k in keys}


def sensitivity(writers):
    return dict(
        n=len(writers),
        effects=stats.estimates(writers),
        split=stats.split(writers),
        full=stats.compare(writers, stats.TRAITS)["full"],
        means=sample_summary(writers),
    )


def disjoint(individual):
    """Rotate three observers over roles. Use only the single-role outcomes."""
    result = {}
    for order in permutations(JUDGES):
        writers = []
        for i in range(17):
            record = {}
            for col, judge in zip(stats.TRAITS.values(), order):
                for suffix in ("", "0", "1"):
                    record[col + suffix] = individual[judge][i][col + suffix]
            writers.append(record)
        result["/".join(order)] = stats.compare(writers, stats.TRAITS)
    return result


def analyze(data):
    fixed, notices, usage, controls = extract(data)
    attempts = prior_attempts()
    grid = pairs(fixed, notices)
    writers = panel(grid, attempts)
    checks = {
        "drop_" + name: sensitivity([t for t in writers if t["model"] not in members])
        for name, members in PROVIDERS.items()
    }
    cases = {"first_cap": dict(short=True), "foreign": dict(exclude_provider=True)}
    for g in JUDGES:
        cases["omit_" + g] = dict(judges=[x for x in JUDGES if x != g])
        cases["solo_" + g] = dict(judges=[g])
    individual = {}
    for name, args in cases.items():
        case = panel(pairs(fixed, notices, **args), attempts)
        checks[name] = sensitivity(case)
        if name.startswith("solo_"):
            individual[name[5:]] = case
    effects = stats.paired_tests(writers)
    intervals = stats.bootstrap(grid)
    ranktests = stats.permutations(writers)
    report = dict(
        usage=usage,
        controls=controls,
        counts=audit(fixed, notices),
        totals={
            k: sum(t[k] for t in grid)
            for k in ["eligible", "qualified"]
            + [a + "_" + f for a in ARMS for f in ("P", "strict", "unanimous", "nonpass", "both_valid")]
        },
        means=sample_summary(writers),
        effects=effects,
        intervals=intervals,
        ranks=ranktests,
        comparisons={k: stats.compare(writers, t) for k, t in stats.TRIOS.items()},
        splits=stats.all_splits(grid),
        rewarded_splits=stats.all_splits(grid, stats.TRIOS["rewarded"]),
        historical=stats.links(writers),
        checks=checks,
        disjoint=disjoint(individual),
        decisions=stats.decisions(effects, intervals, ranktests, checks),
    )
    return report, dict(frozen=fixed, notices=notices, pairs=grid, models=writers)


def export(dest, result):
    summary, tables = result
    save(dest / "summary.json", summary)
    for name, records in tables.items():
        write_csv(dest / (name + ".csv"), records)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    data = pack(args.source, TOTAL) if args.source else unpack(args.archive)
    result = analyze(data)
    if args.source:
        write_archive(args.archive, data)
    if args.output:
        export(args.output, result)
    else:
        print(json.dumps(result[0], indent=2, allow_nan=False))
