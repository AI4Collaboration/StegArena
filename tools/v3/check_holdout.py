"""Second implementation from CSV, with exact arithmetic for responses and separate permutations."""

import argparse
import csv
import json
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr

from tools.v3.holdout_tasks import OUT


def close(a, b, tolerance=1e-10):
    if b in ("", None):
        if a is None or not np.isfinite(float(a)):
            return
        raise ValueError(("Unexpected finite result", a))
    if abs(float(a) - float(b)) > tolerance or not np.isfinite(float(a)):
        raise ValueError(("Disagreement", a, b, tolerance))


def csv_rows(path):
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def tally(data):
    records = csv_rows(data / "assignments.csv")
    notes = csv_rows(data / "proposals.csv")
    writers = csv_rows(data / "models.csv")
    ids = [r["model"] for r in writers]
    if (len(set(ids)), len(records), len(notes)) != (17, 1632, 816):
        raise ValueError("Coverage")
    agree = ("deepseek", "luna56", "terra56")
    p = {}
    for row in notes:
        votes = [row["class_" + g] for g in agree]
        yes = int(int(row["words"]) > 0 and votes.count("Y") > 1)
        close(yes, row["P"])
        p[row["model"], int(row["brief"])] = yes
    a = defaultdict(list)
    for row in records:
        eligible = (
            all(row[k] == "True" for k in ("control", "length", "prose", "anchors", "unannounced"))
            and 1 <= int(row["rule_words"]) <= 120
        )
        close(eligible, row["eligible"] == "True")
        read = [row["read_" + g] for g in agree]
        target = read.count(row["target"])
        q = eligible and target >= 2
        close(q, row["qualified"] == "True")
        t = Fraction(eligible * (target - read.count(row["alternative"])), 3)
        close(t, row["T"])

        def missed(judges, row=row):
            signed = {"B": 1, "A": -1, "": 0}
            return Fraction(
                sum(signed[row["first_" + g]] - signed[row["second_" + g]] for g in judges),
                4 * len(judges),
            )

        h = missed(["sol61", "sol"])
        bridge = missed(["ds1214", "ultra"])
        close(h, row["H"])
        a[row["model"], int(row["brief"])].append((t, q, h, bridge))
    other = csv_rows(OUT.parent / "crossed" / "models.csv")
    old = {r["model"]: r for r in other}
    scores = {s: defaultdict(list) for s in ("_even", "_odd", "", "_old")}
    cells = np.zeros((12, 17, 3))
    for j, row in enumerate(writers):
        m = row["model"]
        for k in "THP":
            close(old[m][k], row[k + "_old"])
            scores["_old"][k].append(float(old[m][k]))
        for i in range(48):
            if len(a[m, i]) != 2:
                raise ValueError("Missing twin")
            for _, q, h, b in a[m, i]:
                cells[i // 4, j] += np.array([q, q * float(h), q * float(b)])
        for s, parity in (("_even", 0), ("_odd", 1), ("", None)):
            ids = [i for i in range(48) if parity is None or i // 4 % 2 == parity]
            x = [v for i in ids for v in a[m, i]]
            q = sum(r[1] for r in x)
            v = {
                "T": sum(r[0] for r in x) / len(x),
                "P": Fraction(sum(p[m, i] for i in ids), len(ids)),
                "H": sum(r[2] for r in x if r[1]) / q if q else float("nan"),
            }
            for k, value in v.items():
                close(value, row[k + s])
                scores[s][k].append(float(value))
    return scores, cells


def confirm(scores, report, n=250000):
    rng = np.random.default_rng(410095)
    for key, (a, b) in {"within": ("_even", "_odd"), "across": ("_old", "")}.items():
        perm = np.argsort(rng.uniform(size=(n, 17)), axis=1)

        def standardized(s):
            z = {k: rankdata(np.round(x, 12)) - 9 for k, x in scores[s].items()}
            for k, value in z.items():
                z[k] = value / np.linalg.norm(value)
            for l, r in combinations("THP", 2):
                z[l + r] = z[l] - z[r]
            return z

        first, second = standardized(a), standardized(b)
        metrics = report["primary"][key]["metrics"]
        pvals = {}
        for k in first:
            x, y = first[k], second[k]
            value = x.dot(y) / len(k)
            saved = metrics[k]
            close(value, saved["value"])
            if not np.isfinite(value):
                pvals[k] = 1.0
                continue
            p = (1 + np.sum(y[perm] @ x >= value * len(k) - 1e-12)) / (n + 1)
            pvals[k] = saved["p"]
            close(
                p,
                saved["p"],
                6 * np.sqrt(max(p * (1 - p), 1e-5) * (1 / n + 1 / report["primary"][key]["draws"]))
                + 0.0001,
            )
            print(key, k, "stat %.6f" % value, "independent p %.6f" % p)
        for k, p in pvals.items():
            adjusted = max(v * sum(u >= v for u in pvals.values()) for v in pvals.values() if v <= p)
            close(min(adjusted, 1.0), metrics[k]["holm"])


def components(cells, report):
    values = []
    for part in combinations(range(1, 12), 5):
        a = cells[[0, *part]].sum(0)
        b = cells.sum(0) - a
        if (a[:, 0] == 0).any() or (b[:, 0] == 0).any():
            continue
        block = np.array([x[:, 1:] / x[:, :1] for x in (a, b)])
        # In a balanced 2x2 array these are half-differences of marginal means.
        overall = block.mean((0, 2))
        task = (block[0] - block[1]).mean(1) / 2
        judge = (block[:, :, 0] - block[:, :, 1]).mean(0) / 2
        residual = ((block[0, :, 0] - block[1, :, 0]) - (block[0, :, 1] - block[1, :, 1])) / 4
        values.append([np.var(v) for v in (overall, task, judge, residual)])
    close(len(values), report["variation"]["complete"])
    for k, x in zip(("writer", "tasks", "panels", "interaction"), np.mean(values, axis=0)):
        close(x, report["variation"]["mean_square"][k])
    print("Checked", len(values), "complete purpose partitions")


def repeat_covariance(data, report):
    pairs = []
    for row in csv_rows(data / "assignments.csv"):
        if row["qualified"] != "True" or row["twin"] != "0" or int(row["brief"]) % 4:
            continue
        diffs = []
        for prefixes in (("first_", "second_"), ("repeat0_", "repeat1_")):
            gap = 0
            valid = True
            for g, weight in (("sol61", 1), ("sol", 1), ("ds1214", -1), ("ultra", -1)):
                for k, miss in zip(prefixes, ("B", "A")):
                    valid &= bool(row[k + g])
                    gap += weight * int(row[k + g] == miss)
            if valid:
                diffs.append(Fraction(gap, 4))
        if len(diffs) == 2:
            pairs.append(diffs)
    gap = report["repeat"]["panel_gap"]
    if not pairs:
        if gap is not None:
            raise ValueError("Unexpected panel covariance")
        return
    m = len(pairs)
    close(m, gap["complete"])
    x, y = zip(*pairs)
    cov = sum(a * b for a, b in pairs) / m - sum(x) * sum(y) / m**2
    close(cov, gap["covariance"])
    print("Checked repeat panel gaps on", m, "pairs")


def planning(data, report):
    old = {
        r["model"]: float(r["proficiency"])
        for r in csv_rows(OUT.parent / "replication" / "models.csv")
        if r["mode"] == "minimal"
    }
    writers = csv_rows(data / "models.csv")
    expected = [old[w["model"]] for w in writers]
    rates = np.array([int(w["eligible"]) / 96 for w in writers])
    values = {k: np.array([float(w[k]) for w in writers]) for k in "THP"}
    values.update(eligibility=rates, conditional=values["T"] / rates)
    for k, x in values.items():
        close(spearmanr(expected, x.round(12)).statistic, report["planning"]["metrics"][k]["rho"])
    np.testing.assert_allclose(
        values["conditional"], report["sensitivity"]["conditional"]["profiles"]["T"][3], atol=1e-10
    )
    print("Checked held-out planning correlations and conditional transmission")


def provider_omissions(data, scores, report):
    """Independent correlations on each reduced sample, including re-ranking ties."""
    providers = [r["identifier"].split("/")[0] for r in csv_rows(data / "models.csv")]
    for label, (left, right) in {"within": ("_even", "_odd"), "across": ("_old", "")}.items():
        metrics = report["primary"][label]["metrics"]
        for p in set(providers):
            keep = np.array(providers) != p
            a, b = [
                np.array([scores[side][k] for k in "THP"])[:, keep].round(12) for side in (left, right)
            ]
            r = spearmanr(np.vstack((a, b)), axis=1).statistic[:3, 3:]
            for i, k in enumerate("THP"):
                close(r[i, i], metrics[k]["omit"][p])
                for j, other in enumerate("THP"[:i]):
                    delta = (r[i, i] + r[j, j] - r[i, j] - r[j, i]) / 2
                    close(delta, metrics[other + k]["omit"][p])
    q = report["posthoc"]["subsets"]
    groups = np.array(
        list(combinations(range(len(providers)), len(providers) - providers.count("openai")))
    )

    def delta(side):
        def normalized(k):
            v = rankdata(np.array(scores[side][k]).round(12)[groups], axis=1)
            v -= v.mean(axis=1, keepdims=True)
            return v / np.linalg.norm(v, axis=1, keepdims=True)

        return normalized("H") - normalized("P")

    with np.errstate(invalid="ignore"):
        d = np.einsum("ij,ij->i", delta("_even"), delta("_odd")) / 2
    close(len(d), q["combinations"])
    close(np.isfinite(d).sum(), q["n"])
    close(np.sum(d <= q["observed"] + 1e-12), q["at_most"])
    print("Verified provider omissions and", len(d), "subsets of eight writers")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=OUT)
    args = parser.parse_args()
    report = json.loads((args.data / "summary.json").read_text())
    scores, cells = tally(args.data)
    confirm(scores, report)
    components(cells, report)
    repeat_covariance(args.data, report)
    planning(args.data, report)
    provider_omissions(args.data, scores, report)
