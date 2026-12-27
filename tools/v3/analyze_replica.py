"""Replay all frozen responses. This entry point never sends an API request."""

import argparse
import json
from pathlib import Path

from tools.v3.analyze_expansion import require
from tools.v3.analyze_scale import write_csv
from tools.v3.expand_u2 import load, save
from tools.v3.replica_bounds import bounds
from tools.v3.replica_replay import ARCHIVE, check_controls, materials, replay, usage
from tools.v3.replica_stats import (
    correlation,
    credit,
    decision,
    paired_effort,
    sign_flips,
    summarize_grid,
)
from tools.v3.replica_tasks import ARMS, graph
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.twin_collect import pack
from tools.v3.twin_tasks import OUT as PREVIOUS


def historical(panel):
    original = load(PREVIOUS / "summary.json")
    older = {v["identifier"]: v for v in original["models"]}
    require(set(older) == {v["identifier"] for v in panel}, "Historical identifiers changed")
    return {
        k: correlation(
            [r[k] for r in panel],
            [older[r["identifier"]]["detect" if k == "detection" else k] for r in panel],
        )
        for k in ("proficiency", "weighted", "alignment", "raw", "detection", "eligible")
    }


def analyze(data):
    obs, first, terminal = replay(data)
    skills, items = materials(obs, first, terminal)
    rows = [{**r, **credit(r)} for r in items]
    arms = {}
    for mode, briefs in ARMS.items():
        records = [r for r in rows if r["mode"] == mode]
        arms[mode] = summarize_grid([s for s in skills if s["mode"] == mode], records, briefs)
        arms[mode]["planning_bounds"] = bounds(arms[mode]["models"])
        if mode == "minimal":
            arms[mode]["transmission"] = sign_flips(records)
    stats = dict(
        resources=usage(data, first, terminal),
        checks=check_controls(obs),
        previous={mode: historical(arm["models"]) for mode, arm in arms.items()},
        arms=arms,
        paired=paired_effort(arms["minimal"], arms["low"], rows),
        decision=decision(arms["minimal"], arms["low"]),
    )
    return stats, skills, rows


def export(dest, result):
    stats, skills, rows = result
    save(dest / "summary.json", stats)
    write_csv(dest / "skills.csv", skills)
    write_csv(dest / "assignments.csv", rows)
    write_csv(
        dest / "models.csv",
        [dict(mode=mode, **row) for mode, arm in stats["arms"].items() for row in arm["models"]],
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    data = pack(args.source, len(graph())) if args.source else unpack(args.archive)
    result = analyze(data)
    if args.source:
        write_archive(args.archive, data)
    if args.output:
        export(args.output, result)
    else:
        print(json.dumps(result[0], indent=2))
