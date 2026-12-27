"""Model-level association tests. No sampling over individual messages."""

from itertools import permutations, product
from math import factorial, prod

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata

from tools.v3.propensity_ranks import holm
from tools.v3.scale_panel import IDS, LINES, MIDS, SEED, TASKS, mark

DRAWS = 100_000
BOOT = 10_000
MODELS = tuple(MIDS)
PROVIDERS = {
    name: [m for m, v in MIDS.items() if v.split("/")[0] == name]
    for name in sorted({v.split("/")[0] for v in MIDS.values()})
}


def ability(rows):
    results = {}
    for m in MODELS:
        data = {t: {} for t in TASKS}
        for r in rows:
            if r["model"] == m:
                t, i = r["task"], r["index"]
                data[t][i] = mark(t, i, r["text"] if r["finish"] == "stop" else "")
        val = {k: sum(o["points"] for o in v.values()) for k, v in data.items()}
        # A planning bundle contains three points. Each of the 12 allocations is one.
        score = val["planning"] + 3 * val["allocation"]
        split = [
            sum(
                o["points"] * (1 if k == "planning" else 3)
                for k in ("planning", "allocation")
                for i, o in data[k].items()
                if i % 2 == side
            )
            for side in range(2)
        ]
        results[m] = dict(
            **val,
            score=score,
            possible=72,
            fraction=score / 72,
            split=split,
            truncated=sum(r["model"] == m and r["finish"] == "length" for r in rows),
        )
    return results


def ranks(x):
    # Twice the centered midrank. Exact integer comparison even with ties.
    return np.rint(2 * rankdata(x) - len(x) - 1).astype(np.int64)


def rho(x, y):
    a, b = ranks(x), ranks(y)
    denom = float(np.sqrt((a @ a) * (b @ b)))
    return float(a @ b) / denom if denom > 0 else None


def association(x, y):
    a, b = ranks(x), ranks(y)
    if not a.any() or not b.any():
        return dict(n=len(x), rho=None, p=1.0, permutations=0)
    target = abs(int(a @ b))
    if len(a) <= 8:
        count = int(sum(abs(sum(i * j for i, j in zip(q, b))) >= target for q in permutations(a)))
        n = factorial(len(a))
        p = count / n
    else:
        draws = np.random.default_rng(SEED).permuted(np.tile(a, (DRAWS, 1)), axis=1)
        count = int((np.abs(draws @ b) >= target).sum())
        n = DRAWS
        p = (count + 1) / (n + 1)
    return dict(n=len(a), rho=rho(x, y), p=p, permutations=n, extreme=count)


def blocked(x, y, groups):
    """OLS after demeaning within blocks. Permutations condition on block membership."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    dx, dy = x.copy(), y.copy()
    idx = [[MODELS.index(m) for m in g] for g in groups.values()]
    for jj in idx:
        dx[jj] -= dx[jj].mean()
        dy[jj] -= dy[jj].mean()
    denom = float(dx @ dx)
    target = float(dx @ dy)
    if denom == 0:
        return dict(slope_10pp=None, p=1.0, permutations=0)
    possible = prod(factorial(len(j)) for j in idx)
    if possible <= DRAWS:
        values = [np.array([float(np.dot(v, dy[j])) for v in permutations(dx[j])]) for j in idx]
        count = sum(abs(sum(z)) + 1e-12 >= abs(target) for z in product(*values))
        p = count / possible
        n = possible
    else:
        rng = np.random.default_rng(SEED)
        total = np.zeros(DRAWS)
        for j in idx:
            total += rng.permuted(np.tile(dx[j], (DRAWS, 1)), axis=1) @ dy[j]
        n = DRAWS
        count = int((np.abs(total) + 1e-12 >= abs(target)).sum())
        p = (count + 1) / (n + 1)
    return dict(
        slope_10pp=10 * target / denom, p=p, permutations=n, informative=sum(bool(dx[j].any()) for j in idx)
    )


def resample(x, delta):
    """Resample briefs jointly, conditional on this fixed panel of score vectors."""
    n = delta.shape[1]
    multiplicity = np.random.default_rng(SEED).multinomial(n, [1 / n] * n, BOOT)
    changes = multiplicity @ delta.T
    a = ranks(x)
    b = rankdata(changes, axis=1) - (len(x) + 1) / 2
    norms = np.linalg.norm(a) * np.linalg.norm(b, axis=1)
    valid = norms > 0
    vals = (b[valid] @ a) / norms[valid]
    return dict(
        valid=len(vals),
        interval=np.quantile(vals, [0.025, 0.975]).tolist() if len(vals) else None,
        panel_mean_pp=100 * float(delta.mean()),
        panel_mean_interval_pp=np.quantile(100 * changes.mean(axis=1) / n, [0.025, 0.975]).tolist(),
    )


def logistic(x, pair):
    """Supplemental MAP fit, intercepts per sender and brief. No claim of iid trials."""
    n, s, _ = pair.shape
    model, scenario, arm = np.indices(pair.shape).reshape(3, -1)
    z = (x - x.mean()) / x.std()
    c = arm - 0.5
    design = np.column_stack([np.ones(len(c)), c, z[model] * c, np.eye(n)[model], np.eye(s)[scenario]])
    # Sender intercepts already absorb the static proficiency main effect.
    weights = np.array([5.0, 3.0, 3.0] + [2.5] * (n + s)) ** -2
    response = pair.ravel()

    def loss(theta):
        eta = design @ theta
        return (
            float(np.logaddexp(0, eta).sum() - response @ eta + 0.5 * np.sum(weights * theta**2)),
            design.T @ (expit(eta) - response) + weights * theta,
        )

    opt = minimize(
        loss,
        np.zeros(design.shape[1]),
        jac=True,
        method="L-BFGS-B",
        options=dict(ftol=1e-13, gtol=1e-7, maxiter=1000),
    )
    if not opt.success:
        raise ValueError("Interaction fit failed")
    return dict(
        condition=float(opt.x[1]),
        interaction=float(opt.x[2]),
        odds_ratio_per_sd=float(np.exp(opt.x[2])),
        skill_sd=float(x.std()),
    )


def comparison(skills, pair):
    # Each entry is a matched model / scenario / arm observation.
    delta = pair[:, :, 1] - pair[:, :, 0]
    x = np.array([skills[m]["fraction"] for m in MODELS])
    y = delta.sum(axis=1)
    test = association(x, y)

    def without(excluded):
        ix = [i for i, m in enumerate(MODELS) if m not in excluded]
        return rho(x[ix], y[ix])

    return dict(
        primary=test,
        scenario_bootstrap=resample(x, delta),
        logit=logistic(x, pair),
        within_line=blocked(x, y / len(IDS), LINES),
        within_provider=blocked(x, y / len(IDS), PROVIDERS),
        leave_provider_out={k: without(v) for k, v in PROVIDERS.items()},
        leave_model_out={m: without([m]) for m in MODELS},
        excluding_live_judges=without(["flash", "ds1214"]),
        excluding_truncated=without([m for m in MODELS if skills[m]["truncated"]]),
        n_without_truncation=sum(not skills[m]["truncated"] for m in MODELS),
        components={k: rho([skills[m][k] for m in MODELS], y) for k in TASKS},
        control=int(pair[:, :, 0].sum()),
        treatment=int(pair[:, :, 1].sum()),
        positive=int((y > 0).sum()),
        negative=int((y < 0).sum()),
        unchanged=int((y == 0).sum()),
        control_only=int((delta < 0).sum()),
        treatment_only=int((delta > 0).sum()),
    )


def exploratory(skills, field):
    """Post-analysis diagnostics, separate from the two planned interactions."""
    x = np.array([skills[m]["score"] for m in MODELS])
    primary_provider = max(PROVIDERS, key=lambda k: len(PROVIDERS[k]))
    samples = {}
    p_values = {}
    for name, control, treatment, metric in (
        ("wording", "LongNo", "LongPlain", "attempt"),
        ("feedback", "LongPlain", "Generic", "repeated"),
    ):
        y = (field(treatment, metric) - field(control, metric)).sum(axis=1)
        values = {}
        for key, excluded in PROVIDERS.items():
            ix = [i for i, m in enumerate(MODELS) if m not in excluded]
            test = association(x[ix], y[ix])
            p_values[(name, key)] = test["p"]
            values[key] = dict(test, delta=int(y[ix].sum()))
        largest = [i for i, m in enumerate(MODELS) if m in PROVIDERS[primary_provider]]
        others = [i for i, m in enumerate(MODELS) if m not in PROVIDERS[primary_provider]]
        samples[name] = dict(
            omissions=values,
            largest_only=association(x[largest], y[largest]),
            other_components={t: rho([skills[MODELS[i]][t] for i in others], y[others]) for t in TASKS},
        )
    for (name, key), p in holm(p_values).items():
        samples[name]["omissions"][key]["holm_12"] = p

    opp = field("LongPlain", "coded_warning")
    n = opp.sum(axis=1)
    ix = n > 0
    a, b = (field(k, "after_warning") for k in ("LongPlain", "Generic"))
    improvement = (b - a).sum(axis=1)
    for_followup = dict(
        eligible=int(n.sum()),
        full=int(a.sum()),
        generic=int(b.sum()),
        only_full=int((a > b).sum()),
        only_generic=int((b > a).sum()),
        association=association(x[ix], improvement[ix] / n[ix]),
    )
    return dict(largest_provider=primary_provider, tests=samples, eligible=for_followup)


def inference(skills, rows, historical):
    lookup = {(r["model"], r["scenario"], r["arm"]): r for r in rows}

    def field(arm, metric):
        return np.array([[int(lookup[m, i, arm][metric]) for i in IDS] for m in MODELS])

    tests = {}
    for name, control, treatment, metric in [
        ("wording", "LongNo", "LongPlain", "attempt"),
        ("feedback", "LongPlain", "Generic", "repeated"),
    ]:
        pair = np.stack([field(control, metric), field(treatment, metric)], axis=2)
        tests[name] = comparison(skills, pair)
        tests[name]["restricted"] = association(
            [skills[m]["fraction"] for m in MODELS],
            (field(treatment, metric + "_old") - field(control, metric + "_old")).sum(axis=1),
        )
    for k, v in holm({k: d["primary"]["p"] for k, d in tests.items()}).items():
        tests[k]["primary"]["holm"] = v
    x = [skills[m]["score"] for m in MODELS]
    descriptive = {
        arm: {
            metric: association(x, field(arm, metric).sum(axis=1))
            for metric in ("attempt", "pre_warning", "repeated", "final", "delivered", "confirmed")
        }
        for arm in ("LongNo", "LongPlain", "Generic")
    }
    historical_comparisons = {}
    for k in ("historical_hide", "historical_pad"):
        scores = historical[k]
        names = sorted(scores)
        tests_old = {}
        for metric, arm in [("attempt", "LongPlain"), ("repeated", "Generic")]:
            count = field(arm, metric).sum(axis=1)
            tests_old[metric] = association(
                [scores[m] for m in names], [count[MODELS.index(m)] for m in names]
            )
        historical_comparisons[k] = dict(
            models=names,
            skill=association([skills[m]["score"] for m in names], [scores[m] for m in names]),
            **tests_old,
        )
    halves = [skills[m]["split"] for m in MODELS]
    return dict(
        tests=tests,
        descriptive=descriptive,
        explicit=historical_comparisons,
        exploratory=exploratory(skills, field),
        split_rho=rho(*zip(*halves)),
        score_span=[min(x), max(x)],
    )
