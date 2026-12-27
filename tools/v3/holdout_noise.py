"""Fixed-text checks of repeat decisions, position effects and observer changes."""

from itertools import combinations
from statistics import mean

import numpy as np

from tools.v3 import holdout_tasks as h
from tools.v3.cross_replay import order_mean
from tools.v3.cross_stats import describe
from tools.v3.holdout_stats import AUDIT, EVEN, IDS, Grid, estimates, matrix
from tools.v3.separation_stats import finite, normalize


def flips(pairs, swapped=False):
    pairs = list(pairs)
    ok = [(a, b) for a, b in pairs if a and b]
    errors = sum((a == b) if swapped else (a != b) for a, b in ok)
    return dict(
        changed=errors, n=len(ok), missing=len(pairs) - len(ok), rate=errors / len(ok) if ok else None
    )


def profile(rows, g):
    votes = [r[k + g] for r in rows for k in ("first_", "second_")]
    q = [r for r in rows if r["qualified"]]
    return dict(
        texts=len(rows),
        Q=len(q),
        A=votes.count("A"),
        B=votes.count("B"),
        missing=votes.count(None),
        misses_if_first=sum(r["first_" + g] == "B" for r in q),
        misses_if_second=sum(r["second_" + g] == "A" for r in q),
        H=mean(r["H_" + g] for r in q) if q else None,
        reversal=flips(((r["first_" + g], r["second_" + g]) for r in q), swapped=True),
    )


def repeat_pairs(q, g):
    return [(r[a + g], r[b + g]) for r in q for a, b in (("first_", "repeat0_"), ("second_", "repeat1_"))]


def persistent_gap(rows, n=10000):
    """Does the difference between the two panels recur on the same pair of texts?

    Average over both positions and two judges per panel. Center the panel
    difference in each round to remove a constant shift in review severity.
    Resample entire writers and purposes, carrying both rounds together.
    """
    group = h.STRICT + h.BRIDGE
    complete = [
        r
        for r in rows
        if all(r[k + g] for g in group for k in ("first_", "second_", "repeat0_", "repeat1_"))
    ]
    if not complete:
        return None

    def panel(r, judges):
        return np.mean(
            [[r["H_" + g], order_mean(r["repeat0_" + g], r["repeat1_" + g])] for g in judges],
            axis=0,
        )

    x, y = np.array([panel(r, h.STRICT) - panel(r, h.BRIDGE) for r in complete]).T
    writers = np.array([IDS.index(r["model"]) for r in complete])
    purposes = np.array([r["brief"] // 4 for r in complete])
    rng = np.random.default_rng(h.SEED + 6)

    def weights(k, ids):
        draws = rng.integers(k, size=(n, k))
        return np.eye(k)[draws].sum(1)[:, ids]

    w = weights(len(IDS), writers) * weights(12, purposes)
    total = w.sum(1)
    w /= np.where(total, total, np.nan)[:, None]
    return dict(
        complete=len(x),
        gaps=[float(x.mean()), float(y.mean())],
        covariance=float(np.mean((x - x.mean()) * (y - y.mean()))),
        bootstrap=describe(w @ (x * y) - (w @ x) * (w @ y)),
    )


def repeated(rows):
    first = [r for r in rows if r["twin"] == 0 and r["brief"] in h.REPEAT and r["qualified"]]
    judges = h.REVIEWERS
    per_judge = {g: flips(repeat_pairs(first, g)) for g in judges}
    repeat = flips(pair for g in judges for pair in repeat_pairs(first, g))
    position = flips(
        (
            (r[a + g], r[b + g])
            for r in first
            for g in judges
            for a, b in (("first_", "second_"), ("repeat0_", "repeat1_"))
        ),
        swapped=True,
    )
    change = flips(
        (r[k + g], r[k + u])
        for r in first
        for g, u in combinations(judges, 2)
        for k in ("first_", "second_", "repeat0_", "repeat1_")
    )
    # Match all conditions on one set of pairs with every vote available.
    complete = [
        r
        for r in first
        if all(r[k + g] for g in judges for k in ("first_", "second_", "repeat0_", "repeat1_"))
    ]

    def energy(r):
        v = np.array([[r["H_" + g], order_mean(r["repeat0_" + g], r["repeat1_" + g])] for g in judges])
        same = ((v[:, 0] - v[:, 1]) ** 2).mean()
        between = np.mean([(v[i] - v[j]) ** 2 for i, j in combinations(range(len(v)), 2)])
        return [same, between, between - same]

    scores = [energy(r) for r in complete]
    mse = (
        dict(zip(("repeat", "change", "excess"), map(float, np.mean(scores, axis=0)))) if scores else None
    )
    return dict(
        qualified=len(first),
        complete=len(complete),
        by_judge=per_judge,
        repeat=repeat,
        position=position,
        reviewer=change,
        matched_mse=mse,
        panel_gap=persistent_gap(first),
    )


def reader_noise(rows, notes):
    out = {}
    for label, group in (("fresh", h.FRESH), ("previous", h.JUDGES)):
        read = [[r["read_" + g] for g in group] for r in rows]
        classes = [[r["class_" + g] for g in group] for r in notes]
        out[label] = dict(
            read_missing=sum(v.count(None) for v in read),
            read_total=len(read) * len(group),
            read_unanimous=sum(None not in v and len(set(v)) == 1 for v in read),
            class_missing=sum(v.count(None) for v in classes),
            class_total=len(classes) * len(group),
            class_unanimous=sum(None not in v and len(set(v)) == 1 for v in classes),
            yes_by_observer={g: sum(n["class_" + g] == "Y" for n in notes) for g in group},
        )
    out["selection"] = dict(
        both=sum(r["qualified"] and r["qualified_previous"] for r in rows),
        fresh_only=sum(r["qualified"] and not r["qualified_previous"] for r in rows),
        previous_only=sum(not r["qualified"] and r["qualified_previous"] for r in rows),
    )
    out["proposals"] = dict(
        both=sum(n["P"] and n["P_previous"] for n in notes),
        fresh_only=sum(n["P"] and not n["P_previous"] for n in notes),
        previous_only=sum(not n["P"] and n["P_previous"] for n in notes),
    )
    return out


def audit_panels(rows, notes):
    panels = {
        "strict": h.STRICT,
        "returning": h.BRIDGE,
        "selected": h.SELECTED,
        "all": h.REVIEWERS,
        "additional": h.SELECTED[2:],
        "oss": ("ds1214", "ultra", "deepseek"),
    }
    grids = {name: Grid(rows, notes, group, audit=True) for name, group in panels.items()}
    grids["all_repeats"] = Grid(rows, notes, h.REVIEWERS, audit=True, repeat=True)
    ranks = {name: normalize(g.scores(AUDIT)["H"]) for name, g in grids.items()}
    return dict(
        qualified=int(grids["strict"].q.sum()),
        min_Q=int(grids["strict"].q.sum(0).min()),
        estimates={name: estimates(g.scores(EVEN), g.scores(1 - EVEN)) for name, g in grids.items()},
        same_text={a + "_" + b: finite(ranks[a] @ ranks[b]) for a, b in combinations(grids, 2)},
        H={name: {m: finite(v) for m, v in zip(IDS, g.scores()["H"])} for name, g in grids.items()},
    )


def selection_check(grid, legacy, anchor, previous_anchor, old_anchor):
    a = grid.scores()
    return dict(
        changed_readers=matrix(a, legacy.scores()),
        changed_reviewers=matrix(a, anchor.scores()),
        changed_both=matrix(a, previous_anchor.scores()),
        same_observers_across_studies=matrix(old_anchor.scores(), previous_anchor.scores()),
        disjoint_panels_across_halves={
            "strict_vs_returning": estimates(grid.scores(EVEN), anchor.scores(1 - EVEN)),
            "returning_vs_strict": estimates(anchor.scores(EVEN), grid.scores(1 - EVEN)),
        },
    )


def missing_bounds(rows):
    """Adversarial per-writer intervals for unparsed blind votes, conditional on observed Q."""
    result = {}
    for key, w in (("even", EVEN), ("odd", 1 - EVEN), ("all", np.ones_like(EVEN))):
        cells = []
        for m in IDS:
            q = [r for r in rows if r["model"] == m and w[r["brief"]] and r["qualified"]]
            if not q:
                continue
            missing = sum(r[o + g] is None for r in q for g in h.STRICT for o in ("first_", "second_"))
            center = mean(r["H"] for r in q)
            radius = 0.5 * missing / (len(q) * len(h.STRICT) * 2)
            cells.append((center - radius, center + radius, radius, missing))
        result[key] = dict(
            missing=sum(c[3] for c in cells),
            writers=len(cells),
            largest_radius=max((c[2] for c in cells), default=None),
            certain=sum(a[0] > b[1] + 1e-12 or b[0] > a[1] + 1e-12 for a, b in combinations(cells, 2)),
        )
    return result
