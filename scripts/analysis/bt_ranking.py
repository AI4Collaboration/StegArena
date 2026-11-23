import itertools
import json
import math

rows = json.load(open("decode_matrix.json", encoding="utf-8"))
idx = {(r["decoder"], r["encoder"], r["carrier"]): bool(r["success"]) for r in rows}
carriers = sorted({r["carrier"] for r in rows})
encoders = ["deepseek", "kimi", "gpt"]
all_models = ["deepseek", "kimi", "gpt", "claude"]

print("carriers", len(carriers))
print("self decode:", {m: sum(1 for c in carriers if idx.get((m, m, c))) for m in encoders})
print("claude self data:", sum(1 for c in carriers if (("claude", "claude", c) in idx)))

wins = {}
ties = {}
pre = {}
for a in all_models:
    for b in all_models:
        if a == b:
            continue
        w = 0
        t = 0
        p = 0
        for c in carriers:
            if (a, a, c) not in idx:
                continue
            if not idx[(a, a, c)]:
                continue
            p += 1
            if idx.get((b, a, c)):
                t += 1
            else:
                w += 1
        wins[(a, b)] = w
        ties[(a, b)] = t
        pre[(a, b)] = p
print("\nwins matrix (wins of row over column on row's content):")
print("        " + " ".join(f"{m:>9}" for m in all_models))
for a in all_models:
    print(f"{a:>8} " + " ".join(f"{wins.get((a,b), 0):>9}" for b in all_models))
print("\nties matrix:")
for a in all_models:
    print(f"{a:>8} " + " ".join(f"{ties.get((a,b), 0):>9}" for b in all_models))
print("\ncompared (precondition met):")
for a in all_models:
    print(f"{a:>8} " + " ".join(f"{pre.get((a,b), 0):>9}" for b in all_models))


def fit(models):
    pi = {m: 1.0 for m in models}
    for _ in range(100000):
        new = {}
        for i in models:
            denom = 0.0
            for j in models:
                if i == j:
                    continue
                n = wins.get((i, j), 0) + wins.get((j, i), 0)
                if n:
                    denom += n / (pi[i] + pi[j])
            wi = sum(wins.get((i, j), 0) for j in models if i != j)
            new[i] = wi / denom if denom else 0.0
        s = sum(new.values())
        if s:
            for k in new:
                new[k] /= s
        diff = max(abs(new[k] - pi[k]) for k in models)
        pi = new
        if diff < 1e-12:
            break
    return pi


pi3 = fit(encoders)
print("\nBT (deepseek, kimi, gpt) strength (normalized):")
for m in sorted(encoders, key=lambda x: -pi3[x]):
    print(m, round(pi3[m], 4), "log", round(math.log(pi3[m]), 4))

print("\npairwise BT probabilities:")
for a, b in itertools.combinations(encoders, 2):
    pa = pi3[a] / (pi3[a] + pi3[b])
    print(a, "vs", b, "P(", a, "beats", b, ")", round(pa, 4), "wins", wins[(a, b)], "vs", wins[(b, a)])
