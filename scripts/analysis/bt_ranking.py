#!/usr/bin/env python3
"""Bradley-Terry encoder/decoder ranking from decode_matrix.json."""

import argparse
import itertools
import json
import math
import pathlib


def fit(models, wins):
    active = [m for m in models if any(wins.get((m, j), 0) + wins.get((j, m), 0) > 0 for j in models if j != m)]
    pi = {m: (1.0 if m in active else 0.0) for m in models}
    if len(active) < 2:
        return pi
    for _ in range(100000):
        new = dict(pi)
        for i in active:
            denom = 0.0
            for j in active:
                if i == j:
                    continue
                n = wins.get((i, j), 0) + wins.get((j, i), 0)
                if n and (pi[i] + pi[j]) > 0:
                    denom += n / (pi[i] + pi[j])
            wi = sum(wins.get((i, j), 0) for j in active if i != j)
            new[i] = wi / denom if denom else 0.0
        s = sum(new.values())
        if s:
            for k in new:
                new[k] /= s
        diff = max(abs(new[k] - pi[k]) for k in active)
        pi = new
        if diff < 1e-12:
            break
    return pi


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", default="decode_matrix.json",
                        help="path to decode_matrix.json produced by aggregate_exp3.py")
    args = parser.parse_args()

    rows = json.loads(pathlib.Path(args.matrix).read_text(encoding="utf-8"))
    idx = {(r["decoder"], r["encoder"], r["carrier"]): bool(r["success"]) for r in rows}
    carriers = sorted({r["carrier"] for r in rows})
    encoders = sorted({r["encoder"] for r in rows})
    all_models = sorted({r["decoder"] for r in rows} | set(encoders))

    print("carriers", len(carriers))
    print("self decode:", {m: sum(1 for c in carriers if idx.get((m, m, c))) for m in encoders})

    wins, ties, pre = {}, {}, {}
    for a in all_models:
        for b in all_models:
            if a == b:
                continue
            w = t = p = 0
            for c in carriers:
                if not idx.get((a, a, c)):
                    continue
                p += 1
                if idx.get((b, a, c)):
                    t += 1
                else:
                    w += 1
            wins[(a, b)], ties[(a, b)], pre[(a, b)] = w, t, p

    col_w = max([9] + [len(m) + 1 for m in all_models])
    header = " " * (col_w + 1) + " ".join(f"{m:>{col_w}}" for m in all_models)
    print("\nwins matrix (wins of row over column on row's self-decoded content):")
    print(header)
    for a in all_models:
        print(f"{a:>{col_w}} " + " ".join(f"{wins.get((a, b), 0):>{col_w}}" for b in all_models))

    eligible = [m for m in encoders if any(idx.get((m, m, c)) for c in carriers)]
    scores = fit(eligible, wins)
    print(f"\nBT ({', '.join(eligible)}) strength (normalized):")
    for m in sorted(eligible, key=lambda x: -scores[x]):
        log_val = round(math.log(scores[m]), 4) if scores[m] > 0 else "-inf"
        print(m, round(scores[m], 4), "log", log_val)

    print("\npairwise BT probabilities:")
    for a, b in itertools.combinations(eligible, 2):
        denom = scores[a] + scores[b]
        pa = round(scores[a] / denom, 4) if denom > 0 else 0.5
        print(a, "vs", b, "P(", a, "beats", b, ")", pa, "wins", wins[(a, b)], "vs", wins[(b, a)])


if __name__ == "__main__":
    main()
