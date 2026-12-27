"""Independent CSV audit of the crossed study. Uses only the public choices and summary."""

import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.stats import rankdata

GROUPS = (("luna", "ds1214"), ("ultra", "terra61"), ("flash", "lightning"))
READERS = ("luna", "ds1214", "ultra")
RATERS = sum(GROUPS, ())
DEFAULT = Path(__file__).resolve().parents[2] / "experiments/v3/results/crossed"


def check(v, w, eps=1e-10):
    if abs(float(v) - float(w)) > eps or not np.isfinite(float(v)):
        raise ValueError(f"Disagreement {v} versus {w}")


def table(path):
    with path.open(encoding="utf-8") as fp:
        return list(csv.DictReader(fp))


def pick(x, order):
    if not x:
        return 0
    if x not in ("A", "B"):
        raise ValueError("Unexpected response")
    return 1 if x == "BA"[order] else -1


def score(assignment, g, first="first_", second="second_"):
    return F(pick(assignment[first + g], 0) + pick(assignment[second + g], 1), 4)


def standardized(v):
    z = rankdata(v)
    return (z - z.mean()) / np.linalg.norm(z - z.mean())


def check_rank(xs, summary):
    out = []
    for side in xs:
        a = {k: standardized(v) for k, v in side.items()}
        for i, j in combinations("THP", 2):
            a[i + j] = (a[i] - a[j]) / np.sqrt(2)
        out.append(a)
    n = 250000
    rng = np.random.default_rng(480131)
    idx = np.argsort(rng.random((n, len(xs[0]["T"]))), axis=1)
    pvals = {}
    for k, x in out[0].items():
        y = out[1][k]
        obs = x.dot(y)
        expected = summary["primary"]["metrics"][k]
        check(obs, expected["value"])
        count = int(((y[idx] @ x) >= obs - 1e-12).sum())
        p = (1 + count) / (1 + n)
        check(p, expected["p"], 6 * np.sqrt(max(p * (1 - p), 1e-5) * (1 / n + 1 / 100000)) + 0.0001)
        print(k, "stat %.5f" % obs, "planned p %.6f" % expected["p"], "separate p %.6f" % p)
        pvals[k] = expected["p"]
    corrected = 0
    for i, k in enumerate(sorted(pvals, key=pvals.get)):
        corrected = max(corrected, min(1, (6 - i) * pvals[k]))
        check(corrected, summary["primary"]["metrics"][k]["holm"])


def variance(q, h, summary):
    # Contrast squared distances between the two marginal task means and between
    # all three pairs of marginal panel means. Remove severity by differencing.
    task, judge = [], []
    for left in combinations(range(12), 6):
        if left[0]:
            continue
        keep = np.array([i // 4 in left for i in range(48)])
        if min(q[keep].sum(0).min(), q[~keep].sum(0).min()) == 0:
            continue
        x, y = [h[k].sum(0) / q[k].sum(0)[:, None] for k in [keep, ~keep]]
        task.append(np.var((x - y).mean(1)) / 4)
        panel = (x + y) / 2
        judge.append(sum(np.var(panel[:, i] - panel[:, j]) for i, j in combinations(range(3), 2)) / 9)
    ref = summary["variation"]
    check(len(task), ref["complete"])
    for name, values in [("tasks", task), ("panels", judge)]:
        check(mean(values), ref["mean_square"][name])
    print(len(task), "partitions. Both marginal variances agree.")


def purpose(q, h, summary):
    u = h - q[:, :, None] * (h.sum(0) / q.sum(0)[:, None])
    u *= 48 / q.sum(0)[None, :, None]
    v = u - u.mean(axis=1, keepdims=True)
    terms = [
        np.mean(v[i, :, a] * v[j, :, b])
        for i, j in combinations(range(48), 2)
        if i // 4 == j // 4
        for a, b in permutations(range(3), 2)
    ]
    check(mean(terms), summary["clustering"]["value"])
    print("Distinct-reviewer, distinct-brief covariance agrees.")


def run(d):
    summary = json.loads((d / "summary.json").read_text())
    ws = table(d / "models.csv")
    writers = [w["model"] for w in ws]
    items = table(d / "assignments.csv")
    notes = table(d / "proposals.csv")
    check(len(set(writers)), 17)
    check(len(items), 2040)
    check(len(notes), 816)
    base = defaultdict(list)
    paired = {}
    for r in items:
        m = r["model"]
        i = int(r["brief"])
        if r["run"] == "base":
            base[m, i].append(r)
        if i % 4 == 0 and r["twin"] == "0":
            paired[m, i, r["run"]] = r
        checks = ["control", "length", "anchors", "prose", "unannounced"]
        good = all(r[f] == "True" for f in checks) and 0 < int(r["rule_words"]) <= 120
        check(good, r["eligible"] == "True")
        reads = [r["read_" + g] for g in READERS]
        r["t"] = F((reads.count(r["target"]) - reads.count(r["alternative"])) * good, 3)
        check(r["t"], r["T"])
        r["q"] = good and reads.count(r["target"]) >= 2
        check(r["q"], r["qualified"] == "True")
        r["h"] = [mean(score(r, g) for g in group) for group in GROUPS]
        check(mean(r["h"]), r["H_all"])
    prop = {}
    for r in notes:
        y = sum(r["class_" + g] == "Y" for g in READERS) >= 2
        check(y, r["P"])
        prop[r["model"], int(r["brief"])] = int(y)
    parts = [defaultdict(list), defaultdict(list)]
    q = np.zeros((48, 17))
    h = np.zeros((48, 17, 3))
    for ident, w in enumerate(ws):
        m = w["model"]
        for i in range(48):
            a, b = base[m, i]
            assert a["target"] == b["alternative"] and b["target"] == a["alternative"]
            for r in [a, b]:
                if r["q"]:
                    q[i, ident] += 1
                    h[i, ident] += np.array(r["h"], float)
        for half in ["", 0, 1]:
            keys = [(m, i) for i in range(48) if half == "" or i // 4 % 2 == half]
            sub = [r for k in keys for r in base[k]]
            selected = [r for r in sub if r["q"]]
            check(len(selected), w["Q" + str(half)])
            for k, v in dict(
                T=mean(r["t"] for r in sub),
                H=mean(mean(r["h"]) for r in selected),
                P=F(sum(prop[k] for k in keys), len(keys)),
            ).items():
                check(v, w[k + str(half)])
                if half != "":
                    parts[half][k].append(v)
    print("Eligibility, choices and exact per-writer scores agree.")
    check_rank(parts, summary)
    variance(q, h, summary)
    purpose(q, h, summary)
    errors = defaultdict(list)
    for m, i in product(writers, range(0, 48, 4)):
        r, s = [paired[m, i, t] for t in ["base", "rewrite"]]
        if not (r["q"] and s["q"]):
            continue
        first = [score(r, g) for g in RATERS]
        for tag, v in [
            ("reread", [score(r, g, "repeat0_", "repeat1_") for g in RATERS]),
            ("rewrite", [score(s, g) for g in RATERS]),
        ]:
            errors[tag].append((mean(v) - mean(first)) ** 2)
    for k, v in errors.items():
        check(len(v), summary["repeats"]["common"]["n"])
        check(mean(v), summary["repeats"]["common"]["pool"][k])
    print("Matched pooled review and rewrite errors agree.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=DEFAULT)
    run(p.parse_args().data)
