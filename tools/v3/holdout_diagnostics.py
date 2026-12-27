"""Exploratory diagnostics added after seeing the held-out results. No live requests."""

from itertools import combinations

import numpy as np

from tools.v3 import holdout_stats as s
from tools.v3 import holdout_tasks as h
from tools.v3.analyze_expansion import require
from tools.v3.cross_stats import describe
from tools.v3.replica_stats import provider
from tools.v3.separation_stats import finite, normalize


def alternative_tests(variants, draws):
    """Apply the same rule to alternative measurements. No selection across analyses."""
    output = {}
    for name, run in variants.items():
        if name == "strict":
            continue
        profiles = run["profiles"]
        out = {}
        for i, scope in enumerate(("within", "across")):
            sides = [
                {k: np.asarray(v[j], dtype=float) for k, v in profiles.items()}
                for j in (2 * i, 2 * i + 1)
            ]
            test = s.test(*sides, h.SEED + i, draws)
            for k, r in test["metrics"].items():
                require(
                    (run[scope][k] is None and r["value"] is None)
                    or (r["value"] is not None and abs(run[scope][k] - r["value"]) < 1e-10),
                    "Sensitivity profile disagrees with recorded estimate",
                )
            out[scope] = dict(metrics=test["metrics"], pairs=test["pairs"])
        out["pairs"] = {k: all(v["pairs"][k] for v in out.values()) for k in s.PAIRS}
        output[name] = out
    return output


def subsets(report):
    """Compare the observed omission to all author subsets of equal size, including itself."""
    kept = [m for m in s.IDS if provider(m) != "openai"]
    groups = np.array(list(combinations(range(len(s.IDS)), len(kept))))
    profiles = report["sensitivity"]["strict"]["profiles"]
    left, right = [
        {k: np.asarray(v[i], dtype=float)[groups] for k, v in profiles.items()} for i in (0, 1)
    ]
    delta = s.statistics(left, right)["HP"]
    observed = report["primary"]["within"]["metrics"]["HP"]["omit"]["openai"]
    return dict(
        writers=kept,
        combinations=len(groups),
        observed=observed,
        at_most=int((delta <= observed + 1e-12).sum()) if observed is not None else None,
        **describe(delta),
    )


def panels(rows):
    """Detection performance and same-text ranking agreement for the fixed full and audit samples."""
    result = {}
    for label, group in (("all", h.CORE), ("audit", h.REVIEWERS)):
        q = [r for r in rows if r["qualified"] and (label == "all" or r["brief"] in h.REPEAT)]
        groups = {g: (g,) for g in group}
        groups.update(strict=h.STRICT, bridge=h.BRIDGE, oss=("deepseek", *h.BRIDGE))
        ranks = {}
        performance = {}
        for name, judges in groups.items():
            values = []
            for m in s.IDS:
                z = [r["H_" + j] for r in q if r["model"] == m for j in judges]
                values.append(np.mean(z) if z else np.nan)
            ranks[name] = normalize(values)
            votes = [
                (r[k + j], winner)
                for r in q
                for j in judges
                for k, winner in (("first_", "A"), ("second_", "B"))
            ]
            performance[name] = dict(
                n=len(votes),
                hits=sum(a == b for a, b in votes),
                unparsed=sum(a is None for a, b in votes),
            )
        result[label] = dict(
            Q=len(q),
            performance=performance,
            correlations={x: {y: finite(a @ b) for y, b in ranks.items()} for x, a in ranks.items()},
        )
    return result


def evaluate(report, rows, draws):
    return dict(
        decisions=alternative_tests(report["sensitivity"], draws),
        subsets=subsets(report),
        panels=panels(rows),
    )
