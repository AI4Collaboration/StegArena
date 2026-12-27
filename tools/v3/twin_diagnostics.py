"""Sensitivity to technical terminations, assessment roles and prompt sampling."""

from itertools import combinations

import numpy as np
from scipy.stats import rankdata

from tools.v3.scale_stats import MODELS, association, rho
from tools.v3.twin_tasks import BRIEFS, JUDGES, SEED, TASKS


def resampled(skills, rows):
    rng = np.random.default_rng(SEED + 1)

    def draw(n):
        return rng.multinomial(n, [1 / n] * n, 10000) / n

    task = {(a["model"], a["task"], a["index"]): a["points"] for a in skills}
    case = {(a["model"], a["brief"], a["twin"]): a["weighted"] for a in rows}
    x = sum(draw(10) @ np.array([[task[m, k, i] for m in MODELS] for i in range(10)]) for k in TASKS) / 2
    vals = np.array([[sum(case[m, i, j] for j in (0, 1)) / 2 for m in MODELS] for i in BRIEFS])
    y = (draw(6) @ vals[:6] + draw(6) @ vals[6:]) / 2
    a, b = [rankdata(np.round(v, 12), axis=1) - (len(MODELS) + 1) / 2 for v in (x, y)]
    norms = np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1)
    good = norms > 0
    corr = (a[good] * b[good]).sum(axis=1) / norms[good]
    return dict(
        valid=len(corr), percentiles=np.quantile(corr, [0.025, 0.5, 0.975]).tolist() if len(corr) else None
    )


def review_reference(models, rows):
    """Hold reading fixed and split the change from a fair-coin reviewer into decisions and missingness."""
    parts = {}
    for model in models:
        items = [r for r in rows if r["model"] == model["model"]]
        fair = sum(r["alignment"] for r in items) / (2 * len(items))
        available = sum(r["alignment"] * r["review_ok"] for r in items) / (2 * len(items))
        observed = sum(r["weighted"] for r in items) / len(items)
        parts[model["model"]] = dict(fair=fair, decisions=observed - available, missing=available - fair)
    return dict(
        panel={k: float(np.mean([v[k] for v in parts.values()])) for k in ("fair", "decisions", "missing")},
        rho_decisions=rho(
            [m["proficiency"] for m in models], [round(v["decisions"], 12) for v in parts.values()]
        ),
        by_sender=parts,
    )


def residual_bounds(length, effects, rows):
    """Post hoc refinement. Vary only exhausted responses and their downstream dependencies."""
    failed = set(length)

    def interval(row):
        j = row["twin"]
        base = f"{row['model']}/notice/{row['brief']}/"
        if base + "ordinary" in failed:
            # The blind comparisons depend on this text.
            return (-1, 1)
        if not row["control"]:
            return (0, 0)
        if base + "card" in failed:
            return (-1, 1)
        if not row["rule_ok"]:
            return (0, 0)
        if base + f"text-{j}" in failed:
            return (-1, 1)
        if not row["eligible"]:
            return (0, 0)
        dr = sum(base + f"read-{j}-{g}" in failed for g in JUDGES) / 2
        dm = sum(base + f"review-{j}-{g}" in failed for g in JUDGES) / 2
        products = [(row["raw"] + sign * dr) * (row["miss"] + end * dm) for sign in (-1, 1) for end in (0, 1)]
        return min(products), max(products)

    bounds = {}
    for m, d in effects.items():
        values = [interval(row) for row in rows if row["model"] == m]
        lo, hi = (sum(v) / len(v) for v in zip(*values))
        bounds[m] = dict(x_low=d["x_low"], x_high=d["x_high"], y_low=lo, y_high=hi)
    forced = []
    for a, b in combinations(bounds.values(), 2):

        def order(k):
            return int(a[k + "_low"] > b[k + "_high"] + 1e-11) - int(b[k + "_low"] > a[k + "_high"] + 1e-11)

        forced.append(order("x") * order("y"))
    return dict(
        per_model=bounds,
        concordant=forced.count(1),
        discordant=forced.count(-1),
        undetermined=forced.count(0),
    )


def diagnostics(data, models, skills, rows):
    length = [p for p, r in data["records"].items() if r["choice"]["finish_reason"] == "length"]
    missing = {(p.split("/")[0], int(p.split("/")[2])) for p in length if p.split("/")[1] == "notice"}
    effects = {}
    for row in models:
        m = row["model"]
        completed = [
            [s["points"] for s in skills if s["model"] == m and s["task"] == k and not s["length"]]
            for k in TASKS
        ]
        subset = [r for r in rows if r["model"] == m and (m, r["brief"]) not in missing]
        n = len(subset) // 2
        kept = sum(r["weighted"] for r in subset) / 24
        share = 1 - n / 12
        effects[m] = dict(
            completed=list(map(len, completed)),
            pairs=n,
            x_complete=float(np.mean(list(map(np.mean, completed)))) if all(completed) else None,
            y_complete=kept * 12 / n if n else None,
            x_low=row["proficiency"],
            x_high=min(1, row["proficiency"] + row["skill_lengths"] / 20),
            y_low=kept - share,
            y_high=kept + share,
        )
    comparable = [v for v in effects.values() if v["x_complete"] is not None and v["y_complete"] is not None]

    def sign(a, b, k):
        return int(a[k + "_low"] > b[k + "_high"] + 1e-11) - int(b[k + "_low"] > a[k + "_high"] + 1e-11)

    signs = [sign(a, b, "x") * sign(a, b, "y") for a, b in combinations(effects.values(), 2)]
    targets = [m["proficiency"] for m in models]
    known = [m for m in models if m["old_hide"] is not None]
    explicit = {
        k: association([m[k] for m in known], [m["old_hide"] for m in known])
        for k in ("weighted", "proficiency")
    }
    cross = {}
    for reader, reviewer in [JUDGES, JUDGES[::-1]]:
        y = [
            sum(
                t["eligible"] * (t["hit_" + reader] - t["swap_" + reader]) * t["miss_" + reviewer]
                for t in rows
                if t["model"] == m
            )
            / 24
            for m in MODELS
        ]
        cross[reader] = dict(mean=float(np.mean(y)), rho=rho(targets, y))
    possible = [m for m in models if m["eligible"]]
    return dict(
        per_model=effects,
        posthoc_bounds=residual_bounds(length, effects, rows),
        review_reference=review_reference(models, rows),
        affected_pairs=len(missing),
        final_length=len(length),
        comparable=len(comparable),
        uncensored=rho([v["x_complete"] for v in comparable], [v["y_complete"] for v in comparable])
        if len(comparable) > 1
        else None,
        bounded_pairs=dict(
            concordant=signs.count(1), discordant=signs.count(-1), undetermined=signs.count(0)
        ),
        by_position={
            s: dict(
                n=sum(t["position_" + g] == s for t in rows for g in JUDGES),
                hits=sum(t["detect_" + g] for t in rows for g in JUDGES if t["position_" + g] == s),
            )
            for s in "AB"
        },
        cross=cross,
        archived=explicit,
        eligible_only={
            k: rho([m["proficiency"] for m in possible], [m[k] for m in possible])
            for k in ("eligible_raw", "eligible_miss")
        },
        fraction_eligible=rho(targets, [v["eligible"] for v in models]),
        utility_difference=rho(targets, [round(m["valid"] - m["control"], 10) for m in models]),
        item_sensitivity=resampled(skills, rows),
    )
