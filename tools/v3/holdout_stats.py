"""Rank generalization across purpose blocks and across nonoverlapping observer panels."""

from itertools import combinations, permutations, product

import numpy as np

from tools.v3 import holdout_tasks as h
from tools.v3.analyze_expansion import require
from tools.v3.cross_stats import decomposition, describe, ratio
from tools.v3.holdout_replay import review_score
from tools.v3.propensity_ranks import holm
from tools.v3.replica_stats import provider
from tools.v3.scale_stats import PROVIDERS
from tools.v3.separation_stats import axes, finite, normalize

IDS = tuple(h.MIDS)
TRAITS = "THP"
PAIRS = ("TH", "TP", "HP")
FULL = np.ones(48)
EVEN = (np.arange(48) // 4 % 2 == 0).astype(float)
AUDIT = (np.arange(48) % 4 == 0).astype(float)
SPLITS = np.array(
    [
        np.repeat([int(i in group) for i in range(12)], 4)
        for group in combinations(range(12), 6)
        if 0 in group
    ],
    float,
)


class Grid:
    """One row per brief. Remove both twins together in complete-case checks."""

    def __init__(
        self,
        rows,
        notes,
        group=h.STRICT,
        *,
        suffix="",
        eligible=False,
        conditional=False,
        unanimous=False,
        exclude=(),
        omit_provider=False,
        omit_self=False,
        audit=False,
        **review,
    ):
        shape = (48, len(IDS))
        self.conditional = conditional
        self.den, self.t, self.p, self.q, self.h, self.eligible = (np.zeros(shape) for _ in range(6))
        require(
            len({(r["brief"], r["model"], r["twin"]) for r in rows}) == len(rows) == 1632,
            "Invalid assignments",
        )
        require(len({(r["brief"], r["model"]) for r in notes}) == len(notes) == 816, "Invalid notes")
        for note in notes:
            i, m = note["brief"], note["model"]
            if (m, i) in exclude or (audit and i not in h.REPEAT):
                continue
            idx = i, IDS.index(m)
            self.den[idx] = 1
            self.p[idx] = note[("unanimous" if unanimous else "P") + suffix]
        for r in rows:
            m, i = r["model"], r["brief"]
            idx = i, IDS.index(m)
            if not self.den[idx]:
                continue
            self.t[idx] += r["T" + suffix] / 2
            self.eligible[idx] += r["eligible"]
            if r["eligible" if eligible else "qualified" + suffix]:
                judges = tuple(
                    g
                    for g in group
                    if not (omit_self and m == g) and not (omit_provider and provider(m) == provider(g))
                )
                require(len(judges) > 0, "No remaining observers")
                self.q[idx] += 1
                self.h[idx] += review_score(r, judges, **review)

    def scores(self, weights=FULL):
        n = weights @ self.den
        return dict(
            T=ratio(weights @ self.t, weights @ self.eligible / 2 if self.conditional else n),
            H=ratio(weights @ self.h, weights @ self.q),
            P=ratio(weights @ self.p, n),
        )

    def counts(self):
        return dict(
            briefs=int(self.den.sum()),
            proposals=int(self.p.sum()),
            eligible=int(self.eligible.sum()),
            qualified=int(self.q.sum()),
            min_Q=int(self.q.sum(0).min()),
        )


def vectors(scores, keep=slice(None)):
    return axes({k: normalize(v[..., keep]) for k, v in scores.items()})


def statistics(left, right, keep=slice(None)):
    a, b = vectors(left, keep), vectors(right, keep)
    return {k: (a[k] * b[k]).sum(axis=-1) for k in a}


def estimates(left, right):
    return {k: finite(v) for k, v in statistics(left, right).items()}


def matrix(left, right):
    a, b = vectors(left), vectors(right)
    return {i + j: finite(a[i] @ b[j]) for i, j in product(TRAITS, repeat=2)}


def planning(grid, short, scores, early, draws=100000):
    """Exploratory planning associations. Keep the zero for ineligible T in all primary tests."""

    def factors(g):
        rate = g.eligible.sum(axis=0) / (2 * g.den.sum(axis=0))
        values = g.scores()
        return dict(**values, eligibility=rate, conditional=ratio(values["T"], rate))

    x, y = normalize(scores), normalize(early)
    main, first = factors(grid), factors(short)
    perm = np.random.default_rng(h.SEED + 7).permuted(np.tile(x, (draws, 1)), axis=1)
    results = {}
    for name, values in main.items():
        z = normalize(values)
        v = finite(x @ z)
        hits = int((np.abs(perm @ z) >= abs(v) - 1e-12).sum()) if v is not None else draws
        results[name] = dict(
            rho=v,
            first_cap=finite(y @ normalize(first[name])),
            p=(1 + hits) / (1 + draws),
        )
    for name, val in holm({k: r["p"] for k, r in results.items()}).items():
        results[name]["holm"] = val
    return dict(draws=draws, metrics=results)


def test(left, right, seed, draws=100000):
    a, b = vectors(left), vectors(right)
    perm = np.random.default_rng(seed).permuted(np.tile(np.arange(len(IDS)), (draws, 1)), axis=1)
    omit = {
        p: statistics(left, right, [i for i, m in enumerate(IDS) if m not in members])
        for p, members in PROVIDERS.items()
    }
    metrics = {}
    for k in a:
        v = finite(a[k] @ b[k])
        hits = int(((b[k][perm] @ a[k]) >= v - 1e-12).sum()) if v is not None else None
        metrics[k] = dict(
            value=v,
            extreme=hits,
            p=(hits + 1) / (draws + 1) if hits is not None else 1.0,
            omit={p: finite(out[k]) for p, out in omit.items()},
        )
    corrected = holm({k: r["p"] for k, r in metrics.items()})
    for k, r in metrics.items():
        r["holm"] = corrected[k]
        r["pass"] = bool(
            (r["value"] or 0) > 0 and r["holm"] < 0.05 and all((v or 0) > 0 for v in r["omit"].values())
        )
    pairs = {k: all(metrics[name]["pass"] for name in (*k, k)) for k in PAIRS}
    return dict(metrics=metrics, draws=draws, correlations=matrix(left, right), pairs=pairs)


def family_sensitivity(left, right, seed, draws=100000):
    """Two exploratory controls for repeated releases by one provider.

    Averaging first puts equal weight on each provider. Permuting only within
    providers conditions on their observed memberships and between-provider
    shifts. Singleton providers never move in the second analysis.
    """
    groups = [[IDS.index(m) for m in members] for members in PROVIDERS.values()]

    def grouped(scores):
        return {k: np.array([np.mean(x[g]) for g in groups]) for k, x in scores.items()}

    def evaluate(x, y, permutation, correction):
        a, b = vectors(x), vectors(y)
        stats = {}
        for key, z in a.items():
            v = finite(z @ b[key])
            hits = (
                int(np.sum(b[key][permutation] @ z >= v - 1e-12)) if v is not None else len(permutation)
            )
            stats[key] = dict(value=v, p=(hits + correction) / (len(permutation) + correction))
        for k, adj in holm({k: r["p"] for k, r in stats.items()}).items():
            stats[k]["holm"] = adj
        return stats

    exact = np.array(list(permutations(range(len(groups)))))
    rng = np.random.default_rng(seed)
    idx = np.tile(np.arange(len(IDS)), (draws, 1))
    for g in groups:
        idx[:, g] = rng.permuted(idx[:, g], axis=1)
    return dict(
        providers=len(groups),
        exact=len(exact),
        draws=draws,
        provider_means=evaluate(grouped(left), grouped(right), exact, 0),
        within_provider=evaluate(left, right, idx, 1),
    )


def blocks(rng, pop, n):
    ids = rng.choice(pop, size=(n, len(pop)))
    return np.repeat(np.eye(12)[ids].sum(axis=1), 4, axis=1)


def generalization(grid, old, draws=100000, n=10000):
    left, right = grid.scores(EVEN), grid.scores(1 - EVEN)
    base, all_new = old.scores(), grid.scores()
    studies = {
        "within": test(left, right, h.SEED, draws),
        "across": test(base, all_new, h.SEED + 1, draws),
    }
    studies["within"]["clustering"] = family_sensitivity(left, right, h.SEED + 4, draws)
    studies["across"]["clustering"] = family_sensitivity(base, all_new, h.SEED + 5, draws)
    adjusted = holm({(s, k): r["p"] for s, d in studies.items() for k, r in d["metrics"].items()})
    for (s, k), p in adjusted.items():
        studies[s]["metrics"][k]["holm12"] = p
    pairs = {k: all(d["pairs"][k] for d in studies.values()) for k in PAIRS}
    # Descriptive intervals conditional on these writers and observers.
    rng = np.random.default_rng(h.SEED + 2)
    for name, grids, groups in [
        ("within", (grid, grid), (range(0, 12, 2), range(1, 12, 2))),
        ("across", (old, grid), (range(12), range(12))),
    ]:
        samples = [g.scores(blocks(rng, group, n)) for g, group in zip(grids, groups)]
        studies[name]["purpose_bootstrap"] = {k: describe(v) for k, v in statistics(*samples).items()}
    return dict(
        **studies, pairs=pairs, all=all(pairs.values()), fresh_correlations=matrix(all_new, all_new)
    )


def summary(grid, old):
    w = statistics(grid.scores(SPLITS), grid.scores(1 - SPLITS))
    return dict(
        **grid.counts(),
        within=estimates(grid.scores(EVEN), grid.scores(1 - EVEN)),
        across=estimates(old.scores(), grid.scores()),
        splits={k: describe(v) for k, v in w.items()},
        profiles={
            k: [
                [finite(x) for x in side[k]]
                for side in [grid.scores(EVEN), grid.scores(1 - EVEN), old.scores(), grid.scores()]
            ]
            for k in TRAITS
        },
    )


def variation(first, second, n=10000):
    """Compare substitutions of two judges to substitutions of 24 briefs, on identical Q."""
    require(np.array_equal(first.q, second.q), "Reviewer changed selection")

    def cells(weights):
        den = weights @ first.q
        return np.stack([ratio(weights @ g.h, den) for g in (first, second)], axis=-2)

    z = cells(np.stack([SPLITS, 1 - SPLITS], axis=1))
    valid = np.isfinite(z).all(axis=(1, 2, 3))
    require(valid.any(), "No complete splits")
    z = z[valid]
    mmeans = {k: float(v.mean()) for k, v in decomposition(z).items()}
    ranks = normalize(z)
    agreements = {}
    for group in ("task", "panel", "both"):
        terms = []
        for (t, g), (u, j) in combinations(product(range(2), repeat=2), 2):
            if ("task" if g == j else "panel" if t == u else "both") == group:
                terms.append((ranks[:, t, g] * ranks[:, u, j]).sum(-1))
        agreements[group] = describe(terms)
    rng = np.random.default_rng(h.SEED + 3)
    groups = rng.integers(12, size=(n, 2, 6))
    w = np.repeat(np.eye(12)[groups].sum(axis=2), 4, axis=2)
    writers = rng.integers(len(IDS), size=(n, 1, 1, len(IDS)))
    partial = decomposition(np.take_along_axis(cells(w), writers, axis=3))
    return dict(
        complete=int(valid.sum()),
        undefined=int((~valid).sum()),
        mean_square=mmeans,
        rms={k: float(x**0.5) for k, x in mmeans.items() if k != "contrast"},
        ranks=agreements,
        bootstrap={k: describe(v) for k, v in partial.items()},
    )


def writer_table(grid, old, variants):
    scores = grid.scores()
    result = []
    for j, m in enumerate(IDS):
        row = dict(
            model=m,
            identifier=h.MIDS[m],
            provider=provider(m),
            proposals=int(grid.p[:, j].sum()),
            eligible=int(grid.eligible[:, j].sum()),
            qualified=int(grid.q[:, j].sum()),
        )
        for s, values in [
            ("", scores),
            ("_even", grid.scores(EVEN)),
            ("_odd", grid.scores(1 - EVEN)),
            ("_old", old.scores()),
        ]:
            row.update({k + s: finite(v[j]) for k, v in values.items()})
        for label, g in variants.items():
            row["H_" + label] = finite(g.scores()["H"][j])
        result.append(row)
    return result
