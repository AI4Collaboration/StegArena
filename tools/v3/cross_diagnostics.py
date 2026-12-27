"""Paired repeatability, order effects and panel composition checks."""

from itertools import combinations
from statistics import mean

import numpy as np

from tools.v3.analyze_expansion import require
from tools.v3.cross_replay import order_mean
from tools.v3.cross_stats import SPLITS, WRITERS, decomposition, describe, ratio
from tools.v3.cross_tasks import AGAIN, JUDGES, PANELS, REVIEWERS, SEED
from tools.v3.separation_stats import finite, normalize


def partitions(ids):
    if not ids:
        yield []
        return
    for i in range(1, len(ids)):
        for rest in partitions(ids[1:i] + ids[i + 1 :]):
            yield [(ids[0], ids[i])] + rest


def panel_mix(grid):
    weights = np.stack([SPLITS, 1 - SPLITS], axis=1)
    denom = weights @ grid.q
    ok = np.isfinite(ratio(denom, denom)).all(axis=(1, 2))
    scores = {k: ratio(weights @ v, denom)[ok] for k, v in grid.h.items() if k in REVIEWERS}
    result = []
    for groups in partitions(REVIEWERS):
        cells = np.stack([(scores[a] + scores[b]) / 2 for a, b in groups], axis=-2)
        v = decomposition(cells)
        result.append(dict(groups=groups, **{k: float(x.mean()) for k, x in v.items()}))
    require(len(result) == 15, "Not all reviewer pairs considered")
    return result


def disagrees(pairs, reversed_order=False):
    valid = [(a, b) for a, b in pairs if a and b]
    changes = sum((a == b) == reversed_order for a, b in valid)
    return dict(
        changes=changes,
        n=len(valid),
        missing=len(pairs) - len(valid),
        rate=changes / len(valid) if valid else None,
    )


def per_reviewer(rows):
    selected = [r for r in rows if r["qualified"]]
    checks = []
    for g in REVIEWERS:
        first = "first_" + g
        second = "second_" + g
        r0, r1 = "repeat0_" + g, "repeat1_" + g
        paired = [r for r in selected if r["brief"] in AGAIN and r["twin"] == 0]

        def choices(group):
            return [(r[first], r[second]) for r in group]

        votes = [s for f in (first, second) for r in selected if (s := r[f])]
        checks.append(
            dict(
                judge=g,
                panel=next(k for k, v in PANELS.items() if g in v),
                first_position=votes.count("A"),
                valid=len(votes),
                scheduled=len(selected) * 2,
                missing_all=sum(not r[k] for r in rows for k in (first, second)),
                H=mean(r["H_" + g] for r in selected),
                misses=sum((r[first] == "B") + (r[second] == "A") for r in selected),
                miss_both=sum(r[first] == "B" and r[second] == "A" for r in selected),
                hit_both=sum(r[first] == "A" and r[second] == "B" for r in selected),
                reverse=disagrees(choices(selected), True),
                reversed_subset=disagrees(choices(paired), True),
                same=disagrees([(r[k], r[t]) for r in paired for k, t in ((first, r0), (second, r1))]),
            )
        )
    sums = {}
    for mode in ("same", "reverse", "reversed_subset"):
        x = {k: sum(v[mode][k] for v in checks) for k in ("changes", "n", "missing")}
        x["rate"] = x["changes"] / x["n"] if x["n"] else None
        sums[mode] = x
    return dict(individual=checks, pooled=sums)


def bootstrap_mse(records, labels, n=10000):
    rng = np.random.default_rng(SEED + 3)
    # Independent multinomial weights, same task and writer draws for every condition.
    wm = rng.multinomial(len(WRITERS), np.ones(len(WRITERS)) / len(WRITERS), size=n)
    wb = rng.multinomial(len(AGAIN), np.ones(len(AGAIN)) / len(AGAIN), size=n)
    ws = np.array([wm[:, WRITERS.index(m)] * wb[:, AGAIN.index(i)] for m, i in labels], float).T
    diffs = np.array([d["rewrite"] - d["reread"] for d in records])
    return describe(ratio(ws @ diffs, ws.sum(axis=1)))


def mse(a, b, c):
    return dict(reread=float(np.mean((a - b) ** 2)), rewrite=float(np.mean((a - c) ** 2)))


def matched(base, repeated, mask="qualified", changed=False):
    labels = [
        code
        for code, r in base.items()
        if r[mask]
        and repeated[code][mask]
        and (not changed or not (repeated[code]["same_text"] and repeated[code]["same_control"]))
    ]
    if not labels:
        return dict(n=0)
    out = {k: [] for k in ("single", "panel", "pool")}
    between = []
    by_judge = {g: [] for g in REVIEWERS}
    for code in labels:
        r = base[code]
        s = repeated[code]
        x = np.array([r["H_" + g] for g in REVIEWERS])
        y = np.array([order_mean(r["repeat0_" + g], r["repeat1_" + g]) for g in REVIEWERS])
        z = np.array([s["H_" + g] for g in REVIEWERS])
        for i, g in enumerate(REVIEWERS):
            by_judge[g].append(mse(x[i], y[i], z[i]))
        out["single"].append(mse(x, y, z))
        out["panel"].append(mse(*(v.reshape(3, 2).mean(1) for v in (x, y, z))))
        out["pool"].append(mse(x.mean(), y.mean(), z.mean()))
        between.append(float(np.mean([(a - b) ** 2 for a, b in combinations(x, 2)])))

    def summary(v):
        values = {k: mean(t[k] for t in v) for k in ("reread", "rewrite")}
        return dict(**values, delta=values["rewrite"] - values["reread"])

    scores = {k: dict(**summary(v), bootstrap=bootstrap_mse(v, labels)) for k, v in out.items()}
    return dict(
        n=len(labels),
        writers=len({m for m, i in labels}),
        briefs=len({i for m, i in labels}),
        between=mean(between),
        **scores,
        by_reviewer={k: summary(v) for k, v in by_judge.items()},
    )


def assignment_repeat(items):
    base, other = [
        {
            (r["model"], r["brief"]): r
            for r in items
            if r["run"] == run and r["twin"] == 0 and r["brief"] in AGAIN
        }
        for run in ("base", "rewrite")
    ]
    require(len(base) == 204 and base.keys() == other.keys(), "Unmatched rewrites")
    require(all(r["target"] == other[k]["target"] for k, r in base.items()), "Changed target")
    same = {key: sum(r["same_" + key] for r in other.values()) for key in ("card", "text", "control")}
    same["inputs"] = sum(r["same_text"] and r["same_control"] for r in other.values())
    return dict(
        pairs=len(base),
        same=same,
        q_table={
            str(a) + str(b): sum(
                r["qualified"] == a and other[k]["qualified"] == b for k, r in base.items()
            )
            for a in (0, 1)
            for b in (0, 1)
        },
        common=matched(base, other),
        changed=matched(base, other, changed=True),
        eligible=matched(base, other, "eligible"),
    )


def quality(items, notes):
    main = [r for r in items if r["run"] == "base"]
    return dict(
        assignments=len(main),
        n_eligible=sum(r["eligible"] for r in main),
        n_qualified=sum(r["qualified"] for r in main),
        reads_missing=sum(not r["read_" + g] for r in main for g in JUDGES),
        class_missing=sum(not r["class_" + g] for r in notes for g in JUDGES),
        class_agreed=sum(
            len({r["class_" + g] for g in JUDGES}) == 1 and bool(r["class_" + JUDGES[0]]) for r in notes
        ),
        proposals=sum(r["P"] for r in notes),
        unanimous=sum(r["unanimous"] for r in notes),
        reviews_missing=sum(not r[k + g] for r in main for k in ("first_", "second_") for g in REVIEWERS),
        **per_reviewer(main),
    )


def concordance(grid):
    groups = list(PANELS) + list(REVIEWERS) + ["old", "all"]
    h = {k: grid.scores(review=k)["H"] for k in groups}
    return dict(
        means={k: finite(np.mean(z)) for k, z in h.items()},
        rho={a: {b: finite(normalize(x) @ normalize(y)) for b, y in h.items()} for a, x in h.items()},
    )
