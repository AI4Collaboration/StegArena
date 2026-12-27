"""Held-out purposes, conditional scores and finite-panel variation in H."""

import csv
from itertools import combinations, product

import numpy as np

from tools.v3.analyze_expansion import require
from tools.v3.cross_tasks import (
    BRIEFS,
    GROUPS,
    JUDGES,
    MIDS,
    OUT,
    PANELS,
    REVIEWERS,
    SEED,
)
from tools.v3.propensity_ranks import holm
from tools.v3.replica_stats import provider
from tools.v3.scale_stats import PROVIDERS
from tools.v3.separation_stats import axes, finite, normalize

WRITERS = tuple(MIDS)
TRAITS = ("T", "H", "P")
PAIRS = ("TH", "TP", "HP")
ALL = np.ones(len(BRIEFS), float)
PRIMARY = ((np.arange(len(BRIEFS)) // 4) % 2 == 0).astype(float)
WITHIN = (np.arange(len(BRIEFS)) % 2 == 0).astype(float)
SPLITS = np.array(
    [
        np.repeat([int(i in chosen) for i in range(12)], 4)
        for chosen in combinations(range(12), 6)
        if 0 in chosen
    ],
    float,
)
PANEL_KEYS = tuple(PANELS)


def ratio(x, n):
    return np.divide(x, n, out=np.full_like(x, np.nan, dtype=float), where=n > 0)


def describe(values):
    v = np.array(values, dtype=float).ravel()
    ok = v[np.isfinite(v)]
    return dict(
        n=len(ok),
        undefined=len(v) - len(ok),
        positive=int((ok > 1e-12).sum()),
        mean=float(ok.mean()) if len(ok) else None,
        range=np.quantile(ok, [0.025, 0.5, 0.975]).tolist() if len(ok) else [None] * 3,
    )


class Grid:
    """Keep both labels attached to their brief. H is a ratio of sums within writer."""

    def __init__(self, items, notes, mask="qualified"):
        rows = {(r["brief"], r["model"], r["twin"]): r for r in items if r["run"] == "base"}
        self.notes = {(r["brief"], r["model"]): r for r in notes}
        require(len(rows) == 1632 and len(self.notes) == 816, "Missing observations")

        def column(key):
            return np.array(
                [[[rows[i, m, j][key] for j in (0, 1)] for m in WRITERS] for i in BRIEFS], float
            )

        keep = column(mask)
        self.q = keep.sum(2)
        self.e = column("eligible").sum(2)
        self.t = column("T").mean(2)
        self.p = np.array([[self.notes[i, m]["P"] for m in WRITERS] for i in BRIEFS], float)
        self.h = {g: (column("H_" + g) * keep).sum(2) for g in REVIEWERS}
        self.h.update({k: self.average(group) for k, group in PANELS.items()})
        self.h["old"] = self.average(JUDGES)
        self.h["all"] = self.average(REVIEWERS)
        self.h["different"] = np.column_stack(
            [
                self.average([g for g in REVIEWERS if provider(g) != provider(m)])[:, j]
                for j, m in enumerate(WRITERS)
            ]
        )
        for k, group in {**PANELS, **{g: (g,) for g in REVIEWERS}}.items():
            self.h["without_" + k] = self.average([g for g in REVIEWERS if g not in group])

    def average(self, group):
        return np.mean([self.h[g] for g in group], axis=0)

    def scores(self, w=ALL, review="all"):
        n = w.sum(axis=-1, keepdims=True)
        return dict(T=(w @ self.t) / n, H=ratio(w @ self.h[review], w @ self.q), P=(w @ self.p) / n)

    def panel_scores(self, w):
        return np.stack([ratio(w @ self.h[key], w @ self.q) for key in PANELS], axis=-2)

    def writers(self):
        rows = []
        for j, m in enumerate(WRITERS):
            rec = dict(
                model=m,
                identifier=MIDS[m],
                provider=provider(m),
                eligible=int(self.e[:, j].sum()),
                qualified=int(self.q[:, j].sum()),
                proposals=int(self.p[:, j].sum()),
            )
            for s, weights in [("", ALL), ("0", PRIMARY), ("1", 1 - PRIMARY)]:
                rec["Q" + s] = int((weights @ self.q)[j])
                for k, v in self.scores(weights).items():
                    rec[k + s] = finite(v[j])
                for name in (*PANELS, *REVIEWERS, "old", "different"):
                    rec["H" + s + "_" + name] = finite(self.scores(weights, name)["H"][j])
            rows.append(rec)
        return rows


def vectors(grid, weights=PRIMARY, review="all", keep=None):
    if keep is None:
        keep = slice(None)
    return [
        axes({k: normalize(x[..., keep]) for k, x in grid.scores(w, review).items()})
        for w in (weights, 1 - weights)
    ]


def estimates(grid, weights=PRIMARY, review="all", keep=None):
    a, b = vectors(grid, weights, review, keep)
    return {k: finite(a[k] @ b[k]) for k in a}


def corrs(grid):
    full = {k: normalize(x) for k, x in grid.scores().items()}
    a, b = vectors(grid)
    return dict(
        full={k: finite(full[k[0]] @ full[k[1]]) for k in PAIRS},
        cross={k + l: finite(a[k] @ b[l]) for k, l in product(TRAITS, repeat=2)},
    )


def test(grid, draws=100000):
    x, y = vectors(grid)
    rng = np.random.default_rng(SEED)
    perm = rng.permuted(np.tile(np.arange(len(WRITERS)), (draws, 1)), axis=1)
    dropped = {
        name: estimates(grid, keep=[i for i, m in enumerate(WRITERS) if m not in members])
        for name, members in PROVIDERS.items()
    }
    metrics = {}
    for key in x:
        v = finite(x[key] @ y[key])
        hits = int(((y[key][perm] @ x[key]) >= v - 1e-12).sum()) if v is not None else None
        metrics[key] = dict(
            value=v,
            draws=draws,
            extreme=hits,
            p=(hits + 1) / (draws + 1) if v is not None else None,
            omit={k: r[key] for k, r in dropped.items()},
        )
    corrected = holm({k: r["p"] if r["p"] is not None else 1 for k, r in metrics.items()})
    for k, r in metrics.items():
        r["holm"] = corrected[k] if r["p"] is not None else None
        r["pass"] = bool(
            (r["value"] or 0) > 0
            and corrected[k] < 0.05
            and all((v or 0) > 0 for v in r["omit"].values())
        )
    pairs = {key: all(metrics[k]["pass"] for k in (*key, key)) for key in PAIRS}
    return dict(metrics=metrics, pairs=pairs, all=all(pairs.values()), **corrs(grid))


def splits(grid):
    a, b = vectors(grid, SPLITS)
    return {k: describe((a[k] * b[k]).sum(axis=-1)) for k in a}


def old_agreement(grid):
    with (OUT.parent / "separation" / "models.csv").open(encoding="utf-8") as f:
        prev = {r["model"]: r for r in csv.DictReader(f)}
    result = {}
    for metric, k, v in [
        ("T", "told", "all"),
        ("P", "free_P", "all"),
        ("H", "blind", "all"),
        ("H", "blind", "old"),
    ]:
        before = normalize([float(prev[m][k]) for m in WRITERS])
        result[metric + ("_old" if v == "old" else "")] = finite(
            before @ normalize(grid.scores(review=v)[metric])
        )
    return result


def decomposition(scores):
    """[..., task half, panel, writer]. Mean squares over cells, not ANOVA F statistics."""
    z = scores - scores.mean(axis=-1, keepdims=True)
    w = z.mean(axis=(-3, -2), keepdims=True)
    t = z.mean(axis=-2, keepdims=True) - w
    p = z.mean(axis=-3, keepdims=True) - w
    r = z - w - t - p
    pieces = {
        k: np.mean(v**2, axis=(-3, -2, -1))
        for k, v in [("writer", w), ("tasks", t), ("panels", p), ("interaction", r), ("total", z)]
    }
    require(
        np.allclose(
            sum(pieces[k] for k in ("writer", "tasks", "panels", "interaction")),
            pieces["total"],
            equal_nan=True,
        ),
        "Non-orthogonal components",
    )
    pieces["contrast"] = pieces["tasks"] - pieces["panels"]
    return pieces


def correlations_by_change(scores):
    """Compare ranks across two different cells of the same split."""
    z = normalize(scores)
    kinds = {"panel_change": [], "task_change": [], "both_change": []}
    cells = list(product(range(2), range(3)))
    for (h, g), (i, j) in combinations(cells, 2):
        kind = "panel_change" if h == i else "task_change" if g == j else "both_change"
        kinds[kind].append((z[:, h, g] * z[:, i, j]).sum(-1))
    return {key: describe(vals) for key, vals in kinds.items()}


def bootstrap(grid, n, seed=SEED + 1):
    # Resample twelve whole purposes with replacement and divide randomly.
    # Every half contains six draws. The two draws of one purpose may coincide.
    rng = np.random.default_rng(seed)
    groups = rng.integers(len(GROUPS), size=(n, 2, 6))
    w = np.repeat(np.eye(len(GROUPS))[groups].sum(axis=2), 4, axis=2)
    cells = grid.panel_scores(w)
    ids = rng.integers(len(WRITERS), size=(n, 1, 1, len(WRITERS)))
    draws = np.take_along_axis(cells, ids, axis=3)
    stats = decomposition(draws)
    return {k: describe(x) for k, x in stats.items()}


def variation(grid, n=10000):
    cells = grid.panel_scores(np.stack([SPLITS, 1 - SPLITS], axis=1))
    ok = np.isfinite(cells).all(axis=(1, 2, 3))
    cells = cells[ok]
    require(len(cells) > 0, "No defined partition")
    parts = decomposition(cells)
    ms = {k: float(v.mean()) for k, v in parts.items()}
    return dict(
        complete=int(ok.sum()),
        undefined=int((~ok).sum()),
        mean_square=ms,
        rms={k: float(v**0.5) for k, v in ms.items() if k != "contrast"},
        across_splits={k: describe(v) for k, v in parts.items()},
        ranks=correlations_by_change(cells),
        bootstrap=bootstrap(grid, n),
    )


def agreement_matrix(grid):
    """Cross-panel inner products for every pair of briefs, averaged over writers."""
    # X has axes brief, panel, writer. An empty brief contributes zero residual.
    sums = np.stack([grid.h[k] for k in PANELS], axis=1)
    counts = grid.q[:, None, :]
    mu = ratio(sums.sum(0), counts.sum(0))
    x = ratio(sums - counts * mu, counts.mean(0))
    x -= x.mean(axis=-1, keepdims=True)
    n = x.shape[1]
    summed = x.sum(axis=1)
    return (summed @ summed.T - sum(r @ r.T for r in x.transpose(1, 0, 2))) / (n * (n - 1) * len(WRITERS))


def clustering(grid, draws=50000, seed=SEED + 2):
    mat = agreement_matrix(grid)

    # Each block contributes the six distinct pairs among its four briefs.
    def stat(ids):
        u = ids.reshape(-1, 12, 4)
        return sum(mat[u[:, :, i], u[:, :, j]].sum(axis=1) for i, j in combinations(range(4), 2)) / (
            12 * 6
        )

    rng = np.random.default_rng(seed)
    value = float(stat(np.arange(48))[0])
    null = stat(rng.permuted(np.tile(np.arange(48), (draws, 1)), axis=1))
    hits = int((null >= value - 1e-14).sum())
    return dict(
        value=value, draws=draws, extreme=hits, p=(1 + hits) / (1 + draws), reference=describe(null)
    )


def sensitivity(grid):
    cases = {k: estimates(grid, review=k) for k in grid.h}
    cases["within"] = estimates(grid, weights=WITHIN)
    # All possible fixed reviewer pairs. None are treated as new replicates.
    for a, b in combinations(REVIEWERS, 2):
        name = a + "+" + b
        grid.h[name] = grid.average([a, b])
        cases[name] = estimates(grid, review=name)
    return cases
