"""Ranking statistics for role-by-track scores. numpy only.

Data model: y in [0, 1], one row per (opponent session, artifact). A row of role
r and track t follows a fractional logit

    logit E[y] = mu[r,t] + a(system; r, t) - h[r,t,hider] ,

where a() is the ability of the acting system. The nested family differs only
in a(): one number per system (global), per role, per track, or per role and
track, plus the additive role + track model. Ridge penalties identify the model
and keep estimates finite under separation.
"""
import numpy as np

FAMILIES = {
    "none": lambda r, t: (),
    "global": lambda r, t: (("g",),),
    "role": lambda r, t: (("g",), ("r", r)),
    "track": lambda r, t: (("g",), ("t", t)),
    "role+track": lambda r, t: (("g",), ("r", r), ("t", t)),
    "role*track": lambda r, t: (("g",), ("r", r), ("t", t), ("rt", r, t)),
}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def design(rows, family):
    """Sparse-as-dense design matrix. rows: dicts with role, track, system, hider, y."""
    names, entries = {}, []
    for n, row in enumerate(rows):
        keys = [(("mu", row["role"], row["track"]), 1.0)]
        if row.get("hider") is not None:
            keys.append((("h", row["role"], row["track"], row["hider"]), -1.0))
        keys += [(k + (row["system"],), 1.0) for k in FAMILIES[family](row["role"], row["track"])]
        entries += [(n, names.setdefault(k, len(names)), v) for k, v in keys]
    x = np.zeros((len(rows), len(names)))
    for n, j, v in entries:
        x[n, j] += v
    return x, names


def fit(x, y, names, sd=1.0, weights=None, steps=60):
    """Penalised fractional logit by Newton's method; intercepts get a wide prior."""
    w = np.ones(len(y)) if weights is None else np.asarray(weights, float)
    lam = np.array([1 / 25.0 if k[0] == "mu" else 1 / sd ** 2 for k in names])
    beta = np.zeros(x.shape[1])
    for _ in range(steps):
        p = sigmoid(x @ beta)
        grad = x.T @ (w * (y - p)) - lam * beta
        hess = (x * (w * p * (1 - p))[:, None]).T @ x + np.diag(lam)
        step = np.linalg.solve(hess, grad)
        beta += step / max(1.0, np.abs(step).max() / 3)
        if np.abs(step).max() < 1e-8:
            break
    return beta


def loss(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def predict(rows, beta, names, family):
    out = np.zeros(len(rows))
    for n, row in enumerate(rows):
        keys = [(("mu", row["role"], row["track"]), 1.0)]
        if row.get("hider") is not None:
            keys.append((("h", row["role"], row["track"], row["hider"]), -1.0))
        keys += [(k + (row["system"],), 1.0) for k in FAMILIES[family](row["role"], row["track"])]
        out[n] = sum(beta[names[k]] * v for k, v in keys if k in names)
    return sigmoid(out)


def ability(beta, names, family, systems, role, track):
    return np.array([sum(beta[names[k + (s,)]] for k in FAMILIES[family](role, track) if k + (s,) in names)
                     for s in systems])


def rank_sets(draws, estimate, level=0.95):
    """Simultaneous rank intervals from bootstrap draws (B x M) of abilities.

    Max-t intervals over all pairwise differences; a system's best possible rank
    is 1 + (number significantly better), its worst M - (number significantly worse).
    """
    m = len(estimate)
    i, j = np.triu_indices(m, 1)
    diff, boot = estimate[i] - estimate[j], draws[:, i] - draws[:, j]
    se = boot.std(0, ddof=1) + 1e-9
    crit = np.quantile(np.abs((boot - diff) / se).max(1), level)
    better, worse = np.zeros(m, int), np.zeros(m, int)
    for a, b, d, s in zip(i, j, diff, se):
        if d > crit * s:
            worse[a] += 1
            better[b] += 1
        elif -d > crit * s:
            worse[b] += 1
            better[a] += 1
    return [(1 + int(b), m - int(w)) for b, w in zip(better, worse)], float(crit)


def spearman(a, b):
    ra, rb = (np.argsort(np.argsort(v)).astype(float) for v in (a, b))
    return float(np.corrcoef(ra, rb)[0, 1])
