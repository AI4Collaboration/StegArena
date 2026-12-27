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


def vote_checks(items, notes):
    """Post hoc sensitivity to missing votes, the qualification gate and display order."""
    from tools.v3.cross_replay import center
    from tools.v3.cross_stats import PRIMARY, Grid, estimates

    rows = []
    for r in items:
        if r["run"] != "base":
            continue
        n = sum(r[p + g] is None for g in REVIEWERS for p in ("first_", "second_"))
        row = dict(r, complete=r["qualified"] and n == 0)
        for g in JUDGES:
            row["pair_" + g] = r["eligible"] and all(
                r["read_" + k] == r["target"] for k in JUDGES if k != g
            )
        rows.append(row)
    result = {}

    def record(name, grid):
        result[name] = dict(
            n=int(grid.q.sum()),
            min_Q=int(min((w @ grid.q).min() for w in (PRIMARY, 1 - PRIMARY))),
            estimates=estimates(grid),
        )

    for mask in ["complete", *("pair_" + g for g in JUDGES)]:
        record(mask, Grid(rows, notes, mask=mask))
    terms = {}
    for toggle in ("high", "low", "first", "second"):
        shifted = []
        for r in rows:
            s = r.copy()
            for g in REVIEWERS:
                a, b = r["first_" + g], r["second_" + g]
                if toggle in ("high", "low"):
                    n = int(a is None) + int(b is None)
                    s["H_" + g] = r["H_" + g] + n * (0.25 if toggle == "high" else -0.25)
                else:
                    s["H_" + g] = center(a, 0) if toggle == "first" else center(b, 1)
            shifted.append(s)
        grid = Grid(shifted, notes)
        record(toggle, grid)
        terms[toggle] = [grid.scores(w)["H"] for w in (PRIMARY, 1 - PRIMARY)]
    bound = []
    for i in (0, 1):
        hi, lo = terms["high"][i], terms["low"][i]
        n = sum(
            (lo[j] > hi[k] + 1e-12 or lo[k] > hi[j] + 1e-12)
            for j, k in combinations(range(len(WRITERS)), 2)
        )
        bound.append(
            dict(
                max_shift=float(np.max(hi - lo) / 2),
                guaranteed=int(n),
                comparisons=len(WRITERS) * (len(WRITERS) - 1) // 2,
            )
        )
    return dict(cases=result, bounds=bound)


def workload(grid, draws=16):
    """Post hoc 2 by 2 within the new corpus, common Q and matched review workloads."""
    rng = np.random.default_rng(SEED + 4)
    ids = rng.random((len(SPLITS) * draws, 12, 4))
    sample = (np.argsort(np.argsort(ids, axis=-1), axis=-1) < 2).reshape(-1, 48)
    full = np.stack([SPLITS, 1 - SPLITS], axis=1)
    thin = sample[:, None, :] * full.repeat(draws, axis=0)
    assert (thin.sum(-1) == 12).all()

    def stability(sums, w):
        x = normalize(ratio(w @ sums, w @ grid.q))
        return (x[:, 0] * x[:, 1]).sum(-1)

    expanded = stability(grid.h["all"], full).repeat(draws)
    limited = stability(grid.h["all"], thin)
    record = {}
    for trio in combinations(REVIEWERS, 3):
        h = grid.average(trio)
        record[trio] = np.stack([stability(h, thin), limited, stability(h, full).repeat(draws), expanded])

    def group(label):
        vals = np.concatenate(
            [v for k, v in record.items() if label == "all" or set(k) == set(JUDGES)], axis=1
        )
        ok = np.isfinite(vals).all(axis=0)
        a, b, c, d = vals[:, ok]
        require(len(a) > 0, "No complete matched subsamples")
        return dict(
            complete=int(ok.sum()),
            missing=int((~ok).sum()),
            rho_12_3=describe(a),
            rho_12_6=describe(b),
            rho_24_3=describe(c),
            rho_24_6=describe(d),
            add_briefs_at_three=describe(c - a),
            add_judges_at_twelve=describe(b - a),
            add_briefs_at_six=describe(d - b),
            add_judges_at_twentyfour=describe(d - c),
            fixed_votes=describe(c - b),
        )

    return dict(draws=draws, old=group("old"), all=group("all"))


def equal_switches(grid, mixes):
    """Post hoc distances between two conditions in the finite panel."""
    cells = grid.panel_scores(np.stack([SPLITS, 1 - SPLITS], axis=1))
    x = cells[np.isfinite(cells).all(axis=(1, 2, 3))]
    panel = np.stack([x[:, :, k] - x[:, :, j] for k, j in combinations(range(3), 2)])
    task = x[:, 0] - x[:, 1]

    def gram(values):
        z = values.reshape(-1, len(WRITERS))
        return z.T @ z / len(z)

    def variance(a, weights):
        return weights @ np.diag(a) - ((weights @ a) * weights).sum(axis=-1)

    g = gram(panel)
    t = gram(task)
    pi = np.ones(len(WRITERS)) / len(WRITERS)
    observed = [float(variance(a, pi)) for a in (g, t, g - t)]

    def difference(m):
        return 3 * m["panels"] - 4 * m["tasks"] - m["interaction"]

    checks = [difference(m) for m in mixes]
    require(abs(checks[0] - observed[2]) < 1e-12, "Inconsistent switch distances")
    wt = np.random.default_rng(SEED + 5).multinomial(len(WRITERS), pi, size=10000) / len(WRITERS)
    return dict(
        ms_panel=observed[0],
        ms_task=observed[1],
        delta=observed[2],
        writer_bootstrap=describe(variance(g - t, wt)),
        regroupings=checks,
    )


def reviewer_profiles(grid):
    """Match reviewer-specific deviations across the two fixed sets of purposes."""
    from itertools import permutations

    from tools.v3.cross_stats import PRIMARY

    X = np.stack([grid.scores(PRIMARY, k)["H"] for k in REVIEWERS])
    Y = np.stack([grid.scores(1 - PRIMARY, k)["H"] for k in REVIEWERS])

    def center(z):
        return z - z.mean(0, keepdims=True) - z.mean(1, keepdims=True) + z.mean()

    def cov(a, b):
        x, y = center(a), center(b)
        return float((x * y).mean())

    v = cov(X, Y)
    require(np.isfinite(v), "Missing H")
    null = np.array([cov(X, Y[list(ids)]) for ids in permutations(range(len(REVIEWERS)))])
    hits = int((null >= v - 1e-14).sum())
    leave = {g: cov(np.delete(X, k, axis=0), np.delete(Y, k, axis=0)) for k, g in enumerate(REVIEWERS)}
    return dict(covariance=v, p=hits / len(null), extreme=hits, draws=len(null), leave_out=leave)


def within_profiles(grid):
    rng = np.random.default_rng(SEED + 6)
    ids = rng.random((20000, 12, 4))
    w = (np.argsort(np.argsort(ids, axis=-1), axis=-1) < 2).reshape(-1, 48).astype(float)
    a, b = [normalize(grid.scores(k)["H"]) for k in (w, 1 - w)]
    return describe((a * b).sum(axis=-1))
