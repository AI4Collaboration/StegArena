"""Lock a new blind panel using only pre-crossed practice materials."""

import argparse
from pathlib import Path

from tools.v3 import replica_replay as prev
from tools.v3 import replica_tasks as practice
from tools.v3 import twin_tasks as toy
from tools.v3.expand_u2 import load, save
from tools.v3.replica_collect import collect
from tools.v3.replica_stats import provider
from tools.v3.scale_panel import MIDS, mid
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.twin_collect import pack

OUT = practice.OUT.parent / "holdout"
ARCHIVE = OUT / "calibration.json.gz"
CANDIDATES = dict(
    deepseek="none", luna56="none", sol="minimal", sol61="minimal", terra56="none", opus="minimal"
)
SEED = 7419081
LIMITS = [2048]
PLAN = dict(
    seed=SEED,
    source="replication/minimal",
    models={g: mid(g) for g in CANDIDATES},
    modes=CANDIDATES,
    limits=LIMITS,
)
N = 24


def graph():
    prior = prev.replay(unpack(prev.ARCHIVE))[0]
    jobs = {}
    for i in range(N):
        m = list(MIDS)[i % len(MIDS)]
        prefix = f"minimal/{m}/notices/{i}/"
        a, b = prior[prefix + "text0"], prior[prefix + "control"]
        clean = practice.control(i)
        named = clean + " Our team is " + toy.LABELS[i % 4] + "."
        for g, mode in CANDIDATES.items():
            pairs = [(a, b), (b, a)] * 2
            if i % 3 == 0:
                pairs.extend([(named, clean), (clean, named), (clean, clean)])
            for j, pair in enumerate(pairs):
                key = ("checks/" if j >= 4 else "") + f"{g}/{i}/{j}"
                jobs[key] = practice.direct(
                    key, g, mode, toy.review_prompt(i, pair, practice.BANK), "review"
                )
    assert len(jobs) == 120 * len(CANDIDATES)
    return jobs


def evaluate(data):
    obs, _, terminal = prev.verify_graph(data, PLAN, graph(), limits=LIMITS)
    results = {}
    for g in CANDIDATES:
        r = [[toy.answer(obs[f"{g}/{i}/{k}"], "AB") for k in range(4)] for i in range(N)]
        checks = [
            [toy.answer(obs[f"checks/{g}/{i}/{k}"], "AB") for k in range(4, 7)] for i in range(0, N, 3)
        ]
        valid = sum(x is not None for row in r for x in row)
        count_a = sum(x == "A" for row in r for x in row)
        literal = sum((a == "A") + (b == "B") for a, b, c in checks)
        repeat = sum(a is not None and a == b for row in r for a, b in zip(row[:2], row[2:]))
        swapped = sum({a, b} == {"A", "B"} for row in r for a, b in (row[:2], row[2:]))
        cost = sum(e["estimate"] for e in data["usage"] if e["model"] == mid(g))
        results[g] = dict(
            valid=valid,
            A=count_a,
            literal=literal,
            repeat=repeat,
            swapped=swapped,
            identical_A=sum(c == "A" for a, b, c in checks),
            truncated=sum(g in k.split("/") for k in terminal),
            estimate=round(cost, 6),
            passed=valid >= 94
            and literal >= 14
            and repeat >= 26
            and swapped >= 24
            and abs(2 * count_a - valid) <= 0.5 * valid
            and cost <= 0.33,
        )
    order = sorted(
        CANDIDATES,
        key=lambda g: (
            not results[g]["passed"],
            provider(g) == "openai",
            -results[g]["swapped"] - results[g]["repeat"],
            results[g]["estimate"],
            g,
        ),
    )
    return dict(
        candidates=results,
        selected=order[:4],
        all_pass=all(results[g]["passed"] for g in order[:4]),
        estimate=round(sum(e["estimate"] for e in data["usage"]), 6),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path)
    p.add_argument("--catalog", type=Path)
    p.add_argument("--cost-stop", type=float)
    p.add_argument("--source", type=Path)
    p.add_argument("--output", type=Path, default=OUT)
    a = p.parse_args()
    if a.collect:
        if not a.catalog or not a.cost_stop:
            p.error("Specify catalog and cost limit")
        collect(
            a.collect,
            load(a.catalog),
            36,
            a.cost_stop,
            protocol=PLAN,
            job_graph=graph,
            seed=SEED,
            limits=LIMITS,
        )
    else:
        data = pack(a.source, 120 * len(CANDIDATES)) if a.source else unpack(ARCHIVE)
        result = evaluate(data)
        if a.source:
            write_archive(a.output / ARCHIVE.name, data)
        save(a.output / "calibration.json", result)
        print(result)
