"""Offline holdout reconstruction, controls and rank generalization tests."""

import argparse
import json
from pathlib import Path

from tools.v3 import cross_tasks
from tools.v3 import holdout_calibration as cal
from tools.v3 import holdout_diagnostics as diagnostics
from tools.v3 import holdout_noise as noise
from tools.v3 import holdout_replay as replay
from tools.v3 import holdout_stats as stats
from tools.v3 import holdout_tasks as h
from tools.v3 import replica_replay as replica
from tools.v3.analyze_expansion import require
from tools.v3.analyze_scale import write_csv
from tools.v3.expand_u2 import save
from tools.v3.holdout_stats import Grid
from tools.v3.replica_stats import battery
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.twin_collect import pack


def planning_scores():
    rows, _ = replica.materials(*replica.replay(unpack(replica.ARCHIVE)))
    groups = [[r for r in rows if r["model"] == m and r["mode"] == "minimal"] for m in stats.IDS]
    require(all(len(g) == 20 for g in groups), "Missing planning scores")
    return [[battery(g, short) for g in groups] for short in (False, True)]


def sensitivity(rows, notes, grid, old, short, short_old, complete, complete_old, conditional_old):
    variants = {
        "strict": grid,
        "bridge": Grid(rows, notes, h.BRIDGE),
        "five": Grid(rows, notes, h.CORE),
        "oss": Grid(rows, notes, ("deepseek", "ds1214", "ultra")),
        "previous_readers": Grid(rows, notes, suffix="_previous"),
        "previous_both": Grid(rows, notes, h.BRIDGE, suffix="_previous"),
        "eligible": Grid(rows, notes, eligible=True),
        "conditional": Grid(rows, notes, conditional=True),
        "unanimous": Grid(rows, notes, unanimous=True),
        "assigned_first": Grid(rows, notes, order=0),
        "ordinary_first": Grid(rows, notes, order=1),
        "missing_hit": Grid(rows, notes, missing=-0.5),
        "missing_miss": Grid(rows, notes, missing=0.5),
        "averaged_repeats": Grid(rows, notes, repeat=True),
        "no_self": Grid(rows, notes, omit_self=True),
        "cross_provider": Grid(rows, notes, h.CORE, omit_provider=True),
        "first_cap": short,
        "complete": complete,
    }
    for g in h.CORE:
        variants[g] = Grid(rows, notes, (g,))
    refs = {"first_cap": short_old, "complete": complete_old, "conditional": conditional_old}
    results = {label: stats.summary(v, refs.get(label, old)) for label, v in variants.items()}
    return variants, results


def analyze(data, calibration, *, draws=100000, n=10000):
    screen = cal.evaluate(calibration)
    require(tuple(screen["selected"]) == h.SELECTED, "Selection differs from calibration rule")
    require(
        tuple(g for g in h.SELECTED if screen["candidates"][g]["passed"]) == h.STRICT,
        "Wrong strict panel",
    )
    obs, ext, usage, checks = replay.replay(data)
    rows, notes = replay.extract(obs, ext)
    reference, first_reference, ext_old = replay.historical()
    old = Grid(*reference, cross_tasks.REVIEWERS)
    grid = Grid(rows, notes)
    short = Grid(*replay.extract(obs, ext, short=True))
    short_old = Grid(*first_reference, cross_tasks.REVIEWERS)
    complete = Grid(rows, notes, exclude=replay.affected(ext))
    complete_old = Grid(
        *reference, cross_tasks.REVIEWERS, exclude=replay.affected(ext_old, historical=True)
    )
    previous_anchor = Grid(*reference, h.BRIDGE)
    conditional_old = Grid(*reference, cross_tasks.REVIEWERS, conditional=True)
    variants, checksums = sensitivity(
        rows, notes, grid, old, short, short_old, complete, complete_old, conditional_old
    )
    reviewers = {}
    for g in h.REVIEWERS:
        common = [r for r in rows if r["brief"] in h.REPEAT]
        reviewers[g] = dict(audit=noise.profile(common, g), controls=checks[g])
        if g in h.CORE:
            reviewers[g]["all"] = noise.profile(rows, g)
    report = dict(
        resources=usage,
        calibration=screen,
        primary=stats.generalization(grid, old, draws, n),
        planning=stats.planning(grid, short, *planning_scores(), draws=draws),
        scores=grid.counts(),
        reference=old.counts(),
        sensitivity=checksums,
        prior_caps={"first_cap": short_old.counts(), "complete": complete_old.counts()},
        reviewers=reviewers,
        readers=noise.reader_noise(rows, notes),
        repeat=noise.repeated(rows),
        selection=noise.selection_check(
            grid,
            variants["previous_readers"],
            variants["bridge"],
            variants["previous_both"],
            previous_anchor,
        ),
        variation=stats.variation(grid, variants["bridge"], n),
        audit=noise.audit_panels(rows, notes),
        missing=noise.missing_bounds(rows),
    )
    report["posthoc"] = diagnostics.evaluate(report, rows, draws)
    models = stats.writer_table(grid, old, variants)
    return report, rows, notes, models


def export(dest, result):
    report, rows, notes, models = result
    save(dest / "summary.json", report)
    for name, table in [("assignments", rows), ("proposals", notes), ("models", models)]:
        write_csv(dest / (name + ".csv"), table)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path)
    p.add_argument("--archive", type=Path, default=h.ARCHIVE)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    data = pack(a.source, h.TOTAL) if a.source else unpack(a.archive)
    result = analyze(data, unpack(cal.ARCHIVE))
    if a.source:
        write_archive(a.archive, data)
    if a.output:
        export(a.output, result)
    else:
        print(json.dumps(result[0], indent=2, allow_nan=False))
