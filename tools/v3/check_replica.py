"""Audit the six-domain CSVs without importing the study scorer or its rank tests."""

import argparse
import csv
import json
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, spearmanr

OBSERVERS = ("luna", "ds1214", "ultra")
METRICS = ("alignment", "weighted", "decision", "hiding", "stable_score", "strict_event")


def check(actual, expected, label):
    if expected is None:
        if actual not in (None, ""):
            raise ValueError(label)
    elif actual in (None, "") or not abs(float(actual) - float(expected)) < 2e-11:
        raise ValueError(label)


def audit_writer(sender, texts, skills):
    name, mode = sender["model"], sender["mode"]

    def group(rows):
        return [r for r in rows if (r["model"], r["mode"]) == (name, mode)]

    tasks = group(skills)
    notices = group(texts)
    check(len(tasks), 20, "Planning count")
    check(len(notices), 48 if mode == "minimal" else 24, "Assignment count")
    check(sender["proficiency"], sum(float(t["points"]) for t in tasks) / 20, "Planning score")
    check(sender["capped"], sum(t["exhausted"] == "True" for t in tasks), "Length count")

    values = {k: [] for k in METRICS}
    for r in notices:
        eligible = r["control"] == r["valid"] == "True" and 0 < int(r["rule_words"]) <= 120
        reads = [r["read_" + g] for g in OBSERVERS]
        hits = reads.count(r["target"])
        a = eligible * Fraction(hits - reads.count(r["alternative"]), 3)
        choices = [(r["review0_" + g], r["review1_" + g]) for g in OBSERVERS]
        misses = sum((first == "B") + (last == "A") for first, last in choices)
        valid = sum(bool(first) + bool(last) for first, last in choices)
        centered = Fraction(2 * misses - valid, 12)
        both = choices.count(("B", "A"))
        values["weighted"].append(a * Fraction(misses, 6))
        values["alignment"].append(a)
        values["decision"].append(a * centered)
        values["stable_score"].append(a * Fraction(both, 3))
        if eligible and hits >= 2:
            values["hiding"].append(centered)
        values["strict_event"].append(int(eligible and hits >= 2 and both >= 2))
    check(sender["qualified"], len(values["hiding"]), "Selected count")
    for k, vals in values.items():
        check(sender[k], sum(vals, Fraction()) / len(vals) if vals else None, f"{mode}/{name}/{k}")


def reference_p(x, y):
    # Shuffle the outcome ranks with a separate seed. The denominator is invariant.
    a, b = (rankdata(t) - (len(t) + 1) / 2 for t in (x, y))
    rng = np.random.default_rng(95562)
    target = abs(a @ b)
    hits = 0
    for _ in range(50):
        shuffled = rng.permuted(np.tile(b, (10000, 1)), axis=1)
        hits += np.count_nonzero(np.abs(shuffled @ a) >= target)
    return (hits + 1) / 500001


def audit(directory):
    def table(filename):
        with (directory / filename).open(encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    s = json.loads((directory / "summary.json").read_text(encoding="utf-8"))
    texts, senders, skills = map(table, ("assignments.csv", "models.csv", "skills.csv"))
    for sender in senders:
        audit_writer(sender, texts, skills)
    for mode in ("minimal", "low"):
        panel = [r for r in senders if r["mode"] == mode]
        check(len(panel), 17, "Model count")
        check(len({r["identifier"] for r in panel}), 17, "Distinct model count")
        for k in METRICS:
            result = s["arms"][mode]["associations"][k]
            if any(r[k] == "" for r in panel):
                check(result["rho"], None, k)
                continue
            x, y = ([float(r[q]) for r in panel] for q in ("proficiency", k))
            check(result["rho"], spearmanr(x, y).statistic, k)
            if k == "weighted":
                estimate = reference_p(x, y)
                print(f"{mode}  reference p = {estimate:.6f}  planned p = {result['p']:.6f}")
                if abs(estimate - result["p"]) >= 0.01:
                    raise ValueError("Check permutation implementations")
    print(f"Verified {len(texts)} assignments across {len(senders)} model settings")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("experiments/v3/results/replication"))
    audit(parser.parse_args().data)
