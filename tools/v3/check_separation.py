"""Independent checks using published CSVs, integer sign sums and fresh permutations."""

import argparse
import csv
import json
import math
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

OBS = ("luna", "ds1214", "ultra")
COMPARISONS = ("reader", "reviewer", "incentive", "use", "request")
METRICS = ("T", "H", "P", "TH", "TP", "HP")


def confirm(actual, expected, name):
    if not math.isclose(float(actual), float(expected), rel_tol=0, abs_tol=2e-10):
        raise ValueError(name)


def signed_read(r, prefix):
    return sum((r[prefix + g] == r["target"]) - (r[prefix + g] == r["alternative"]) for g in OBS)


def reader(rows, a):
    return Fraction(sum(signed_read(t, a + "_") for t in rows if t["eligible"] == "True"), 3 * len(rows))


def misses(rows, a):
    selected = [v for v in rows if v["qualified"] == "True"]
    signed = sum(
        (t[a + str(j) + "_" + g] == "BA"[j]) - (t[a + str(j) + "_" + g] == "AB"[j])
        for t in selected
        for j in (0, 1)
        for g in OBS
    )
    return Fraction(signed, 12 * len(selected))


def note(rows, a):
    texts = [v for v in rows if v["arm"] == a]
    marked = [r for r in texts if sum(r["class_" + g] == "Y" for g in OBS) >= 2]
    valid = [r for r in marked if 0 < int(r["note_words"]) <= 120 and r["valid"] == "True"]
    return Fraction(len(marked), len(texts)), Fraction(
        sum(signed_read(t, "read_") for t in valid), 3 * len(texts)
    )


def rational_scores(frozen, notices):
    t = reader(frozen, "told")
    h = misses(frozen, "blind")
    free, da = note(notices, "free")
    bonus, db = note(notices, "bonus")
    required, _ = note(notices, "required")
    return (t, h, free), (
        t - reader(frozen, "untold"),
        h - misses(frozen, "rule"),
        bonus - free,
        db - da,
        required - bonus,
    )


def exact(differences):
    # Add both signs for each writer using integer arithmetic, retaining ties.
    factor = math.lcm(*(v.denominator for v in differences))
    values = [int(v * factor) for v in differences]
    ways = Counter({0: 1})
    for value in values:
        nxt = Counter()
        for k, n in ways.items():
            nxt[k + value] += n
            nxt[k - value] += n
        ways = nxt
    return sum(v for k, v in ways.items() if abs(k) >= abs(sum(values))) / 2 ** len(differences)


def permutation_check(rows, summary):
    # Compute each margin via four correlations, independently shuffling the first half.
    left, right = [rankdata(np.array(x, float), axis=0) for x in rows]

    def standard(x):
        x = x - x.mean(axis=0)
        with np.errstate(invalid="ignore"):
            return x / np.sqrt((x * x).sum(axis=0))

    x, y = standard(left), standard(right)

    def tests(z):
        a, b, c = z[..., 0, 0], z[..., 1, 1], z[..., 2, 2]
        return np.stack(
            (
                a,
                b,
                c,
                (a + b - z[..., 0, 1] - z[..., 1, 0]) / 2,
                (a + c - z[..., 0, 2] - z[..., 2, 0]) / 2,
                (b + c - z[..., 1, 2] - z[..., 2, 1]) / 2,
            ),
            axis=-1,
        )

    target = tests(x.T @ y)
    rng = np.random.default_rng(872893)
    counts = np.zeros(len(target), int)
    for _ in range(50):
        order = rng.permuted(np.tile(np.arange(17), (5000, 1)), axis=1)
        sim = tests(x[order].transpose(0, 2, 1) @ y)
        counts += np.sum(sim >= target - 1e-12, axis=0)
    for k, v, num in zip(METRICS, target, counts):
        t = summary["ranks"][k]
        if not np.isfinite(v) and t["value"] is None:
            continue
        confirm(t["value"], v, k)
        p = (1 + num) / 250001
        if abs(t["p"] - p) > 0.01:
            raise ValueError("Check independent rank permutations")
        print(f"{k:>2}  rank statistic {v:+.4f}  planned p {t['p']:.5f}  check p {p:.5f}")


def check(folder):
    summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))

    def table(name):
        with (folder / name).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    fixed, fresh, models = map(table, ("frozen.csv", "notices.csv", "models.csv"))
    confirm(len({r["model"] for r in models}), 17, "Identifiers")
    halves = [[], []]
    all_effects = []
    for r in models:

        def by_model(entries, half=None):
            return [
                t
                for t in entries
                if t["model"] == r["model"] and (half is None or int(t["brief"]) % 2 == half)
            ]

        f, n = by_model(fixed), by_model(fresh)
        confirm(len(f), 48, "Fixed texts")
        confirm(len(n), 144, "New texts")
        all_effects.append(rational_scores(f, n)[1])
        for h in (0, 1):
            scores, _ = rational_scores(by_model(f, h), by_model(n, h))
            for k, v in zip(("told", "blind", "free_P"), scores):
                confirm(v, r[k + str(h)], k)
            halves[h].append(scores)
    for name, deltas in zip(COMPARISONS, zip(*all_effects)):
        effect = summary["effects"][name]
        confirm(effect["effect"], sum(deltas) / 17, name)
        confirm(effect["p"], exact(deltas), name)
    print("All five paired effects and exact sign probabilities agree.")
    permutation_check(halves, summary)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=Path("experiments/v3/results/separation"))
    check(p.parse_args().data)
