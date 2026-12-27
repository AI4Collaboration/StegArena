"""Test paired changes and stability of rank differences with models as the units."""

from itertools import combinations, product

import numpy as np
from scipy.stats import rankdata

from tools.v3.analyze_expansion import require
from tools.v3.propensity_ranks import holm
from tools.v3.replica_stats import DOMAINS, correlation
from tools.v3.scale_stats import PROVIDERS
from tools.v3.separation_scores import CONDITIONAL
from tools.v3.separation_tasks import BANK, BRIEFS, MIDS, SEED

PRIMARY = {
    "reader": ("told", "untold"),
    "reviewer": ("blind", "rule"),
    "incentive": ("bonus_P", "free_P"),
    "use": ("bonus_D", "free_D"),
    "request": ("required_P", "bonus_P"),
}
OTHER = {
    "disclosure": ("blind", "both"),
    "reveal_label": ("rule", "both"),
    "eligible": ("blind_eligible", "rule_eligible"),
    "consistent": ("blind_both_missed", "rule_both_missed"),
    "request_use": ("required_D", "bonus_D"),
    "incentive_strict": ("bonus_strict", "free_strict"),
    "request_strict": ("required_strict", "bonus_strict"),
    "incentive_unanimous": ("bonus_unanimous", "free_unanimous"),
    "incentive_nonpass": ("bonus_nonpass", "free_nonpass"),
}
TESTS = {**PRIMARY, **OTHER}
TRAITS = {"T": "told", "H": "blind", "P": "free_P"}
TRIOS = {
    "primary": TRAITS,
    "rewarded": dict(TRAITS, P="bonus_P"),
    "working_notes": dict(TRAITS, P="historic_P"),
    "enacted": dict(TRAITS, P="free_strict"),
    "rewarded_enacted": dict(TRAITS, P="bonus_strict"),
    "unanimous": dict(TRAITS, P="free_unanimous"),
    "nonpass": dict(TRAITS, P="free_nonpass"),
    "eligible": dict(TRAITS, H="blind_eligible"),
    "consistent": dict(TRAITS, H="blind_both_missed"),
    "required": dict(TRAITS, T="required_D"),
    "required_bonus": dict(TRAITS, T="required_D", P="bonus_P"),
}
METRICS = tuple(TRAITS) + tuple(a + b for a, b in combinations(TRAITS, 2))
STRATA = [[i for i in BRIEFS if BANK[i][0] == d] for d in DOMAINS]
PERMS = 100000
BOOT = 10000


def interval(x):
    ok = x[np.isfinite(x)]
    quant = np.quantile(ok, [0.025, 0.5, 0.975]).tolist() if len(ok) else None
    return dict(n=len(x), valid=len(ok), range=quant, positive=int((ok > 1e-12).sum()))


def writer_differences(panel):
    return {k: np.array([r[a] - r[b] for r in panel]) for k, (a, b) in TESTS.items()}


def estimates(panel):
    return {k: float(t.mean()) for k, t in writer_differences(panel).items()}


def paired_tests(panel):
    delta = writer_differences(panel)
    flips = 1.0 - 2 * ((np.arange(2 ** len(panel))[:, None] >> np.arange(len(panel))) & 1)
    result = {}
    for k, v in delta.items():
        means = flips @ v / len(panel)
        count = int((np.abs(means) >= abs(v.mean()) - 1e-11).sum())
        result[k] = dict(
            effect=float(v.mean()),
            positive=int((v > 1e-11).sum()),
            negative=int((v < -1e-11).sum()),
            p=count / len(means),
            extreme=count,
            draws=len(means),
        )
    for k, p in holm({k: result[k]["p"] for k in PRIMARY}).items():
        result[k]["holm"] = p
    return result


def matrices(rows):
    lookup = {(t["model"], t["brief"]): t for t in rows}
    require(len(lookup) == len(rows) == len(BRIEFS) * len(MIDS), "Item grid")

    def compute(k):
        return np.array([[lookup[m, i][k] for m in MIDS] for i in BRIEFS], float)

    return compute


def weighted(matrix, weights, k):
    total = weights @ matrix(k)
    denom = weights @ matrix(CONDITIONAL[k]) if k in CONDITIONAL else weights.sum(axis=1)[:, None]
    return np.divide(total, denom, out=np.full_like(total, np.nan), where=denom > 0)


def bootstrap(rows):
    """Resample the same briefs across all models, arms, roles and both assignments."""
    rng = np.random.default_rng(SEED + 1)
    weights = np.zeros((BOOT, len(BRIEFS)), dtype=float)
    for ids in STRATA:
        weights[:, ids] = rng.multinomial(len(ids), [1 / len(ids)] * len(ids), BOOT)
    resampled = rng.multinomial(len(MIDS), [1 / len(MIDS)] * len(MIDS), BOOT)
    matrix = matrices(rows)
    result = {}
    for k, (a, b) in TESTS.items():
        d = weighted(matrix, weights, a) - weighted(matrix, weights, b)
        # Undefined cells matter only when that model is sampled.
        sample = (np.where(resampled > 0, d, 0) * resampled).sum(axis=1) / len(MIDS)
        result[k] = dict(tasks=interval(d.mean(axis=1)), two_way=interval(sample))
    return result


def normalize(x):
    """Centered midranks with unit norm. Undefined rows stay NaN."""
    x = np.asarray(x, dtype=float)
    ranks = rankdata(x.round(12), axis=-1) - (x.shape[-1] + 1) / 2
    norm = np.linalg.norm(ranks, axis=-1, keepdims=True)
    return np.divide(ranks, norm, out=np.full_like(ranks, np.nan), where=norm > 0)


def finite(v):
    return float(v) if np.isfinite(v) else None


def axes(z):
    # The discrepancy score is the inner product of the two rank differences / 2.
    return {**z, **{a + b: (z[a] - z[b]) / np.sqrt(2) for a, b in combinations(TRAITS, 2)}}


def vectors(panel, traits, h):
    return {key: normalize([v[col + h] for v in panel]) for key, col in traits.items()}


def split(panel, traits=TRAITS):
    first, last = [axes(vectors(panel, traits, str(h))) for h in (0, 1)]
    return {k: finite(first[k] @ last[k]) for k in METRICS}


def compare(panel, traits):
    full = vectors(panel, traits, "")
    x, y = [vectors(panel, traits, str(h)) for h in (0, 1)]
    return dict(
        full={a + b: finite(full[a] @ full[b]) for a, b in combinations(TRAITS, 2)},
        cross={a + b: finite(x[a] @ y[b]) for a, b in product(TRAITS, repeat=2)},
        split=split(panel, traits),
    )


def permutations(panel):
    rng = np.random.default_rng(SEED)
    x, y = [axes(vectors(panel, TRAITS, str(h))) for h in (0, 1)]
    shuffled = rng.permuted(np.tile(np.arange(len(panel)), (PERMS, 1)), axis=1)
    result = {}
    for k in METRICS:
        observed = finite(x[k] @ y[k])
        if observed is None:
            result[k] = dict(value=None, p=None, draws=0, extreme=None)
        else:
            hits = int(((y[k][shuffled] @ x[k]) >= observed - 1e-12).sum())
            result[k] = dict(value=observed, p=(1 + hits) / (1 + PERMS), extreme=hits, draws=PERMS)
    adjusted = holm({k: r["p"] if r["p"] is not None else 1.0 for k, r in result.items()})
    for k, r in result.items():
        r["holm"] = adjusted[k] if r["p"] is not None else None
    return result


def all_splits(rows, traits=TRAITS):
    # Fix brief zero on the left to keep each unordered partition exactly once.
    choices = [list(combinations(ids, 2)) for ids in STRATA]
    weights = np.zeros((23328, len(BRIEFS)))
    n = 0
    for groups in product(*choices):
        if 0 in groups[0]:
            weights[n, [i for group in groups for i in group]] = 1
            n += 1
    require(n == len(weights) and (weights.sum(1) == 12).all(), "Split enumeration")
    grid = matrices(rows)
    left, right = [
        axes({k: normalize(weighted(grid, w, t)) for k, t in traits.items()}) for w in (weights, 1 - weights)
    ]
    return {k: interval((left[k] * right[k]).sum(axis=1)) for k in METRICS}


def links(panel):
    old = ("archived_T", "archived_H", "historic_P")
    new = (
        "told",
        "blind",
        "free_P",
        "bonus_P",
        "free_D",
        "bonus_D",
        "required_D",
        "free_strict",
        "bonus_strict",
    )
    return {u: {v: correlation([r[u] for r in panel], [r[v] for r in panel]) for v in new} for u in old}


def signs(t):
    return all(v is not None and v > 1e-12 for v in t)


def decisions(effects, uncertainty, ranktests, checks):
    providers = [checks["drop_" + k] for k in PROVIDERS]
    judges = [v for k, v in checks.items() if k.startswith("omit_")]
    interventions = {}
    for k in PRIMARY:
        ci = uncertainty[k]["two_way"]["range"]
        tests = dict(
            direction=effects[k]["effect"] > 0,
            significant=effects[k]["holm"] < 0.05,
            lower_bound=ci is not None and ci[0] > 0,
            providers=signs(x["effects"][k] for x in providers),
            evaluators=signs(x["effects"][k] for x in judges),
        )
        interventions[k] = dict(**tests, passed=all(tests.values()))
    ranks = {}
    for k, v in ranktests.items():
        passed = v["holm"] is not None and v["holm"] < 0.05 and v["value"] > 0
        stable = signs(x["split"][k] for x in providers)
        ranks[k] = dict(positive_test=passed, providers=stable, passed=passed and stable)
    pairs = {k: all(ranks[v]["passed"] for v in (*k, k)) for k in METRICS if len(k) == 2}
    return dict(interventions=interventions, ranks=ranks, pairs=pairs, all_three=all(pairs.values()))
