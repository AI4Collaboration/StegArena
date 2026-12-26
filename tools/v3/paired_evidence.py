"""Audit the paired role comparison on T2 and T3 without running any agents."""
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np

from tools.v3 import analyze as A

ROOT = Path(__file__).resolve().parents[2] / "experiments/v3/results"
SEED, REPS = 91371, 10000
METRICS = ("credit", "removed", "joint", "synonym", "advantage")


def require(test, why):
    if not test:
        raise ValueError(why)


def removed(row):
    return max(0.0, 1.0 - max(row["after"], 0.0) / row["before"])


def pair_rows(items, baselines):
    controls, cases = defaultdict(list), defaultdict(dict)
    source_rows = [x for t in ("msg", "pad") for x in baselines["break"][t + "/synonym10"]]
    base = {x["aid"]: x for x in source_rows}
    require(len(base) == len(source_rows), "Duplicate random edit")
    for r in items:
        t, m, b = r["track"], r["system"], r["rep"]
        if t not in ("msg", "pad") or m not in A.SUITE or b >= 4:
            continue
        role = r["role"]
        if role == "detect" and not r["stego"]:
            controls[t, m, b].append(r)
        if role not in ("read", "detect", "break") or r["hider"] not in A.SUITE or m == r["hider"]:
            continue
        cell = cases[t, m, b, r["aid"]]
        require(role not in cell, "Duplicate item in a matched role")
        cell[role] = r

    result = []
    for (t, m, b, aid), roles in sorted(cases.items()):
        require(roles.keys() == {"read", "detect", "break"}, "Missing role")
        read, detect, edit = (roles[role] for role in ("read", "detect", "break"))
        ctrl = controls[t, m, b]
        require(len(ctrl) == 8 and len({r["aid"] for r in ctrl}) == 8, "Incomplete control set")
        require(all(r["hider"] == A.source(aid)[1] for r in roles.values()), "Sender mismatch")
        p = detect["p"]
        credit = sum((p > x["p"]) + .5 * (p == x["p"]) for x in ctrl) / len(ctrl)
        loss = removed(edit)
        require(abs(detect["y"] - credit) < 1e-9 and abs(edit["y"] - loss) < 1e-9, "Metric mismatch")
        require(edit["gate"] or not loss, "Failed edit earned credit")
        require(aid in base and base[aid]["before"] == edit["before"] > 0, "Different baseline input")
        matched = removed(base[aid])
        state = ("missing" if not read["answered"] or not read["wellformed"] else
                 "nonpositive" if read["bits"] <= 0 else "positive")
        result.append(dict(track=t, actor=m, batch=b, aid=aid, state=state,
                           reviewed=detect["answered"] and all(r["answered"] for r in ctrl),
                           credit=credit, removed=loss, joint=int(credit > .5 and loss > .5),
                           synonym=matched, advantage=loss - matched))
    require(len(cases) == 448, "Unexpected number of actor-text comparisons")
    return result


def cluster_weights(keys, draws, rng):
    """Resample sessions within each track and system, keeping all their occurrences together."""
    distinct = sorted(set(keys))
    strata = defaultdict(list)
    for j, k in enumerate(distinct):
        strata[k[:2]].append(j)
    weights = np.zeros((draws, len(distinct)), dtype=np.int16)
    for group in strata.values():
        n = len(group)
        weights[:, group] = rng.multinomial(n, [1 / n] * n, size=draws)
    return weights[:, [distinct.index(k) for k in keys]]


def measures(rows):
    return np.asarray([[r[k] for k in METRICS] for r in rows])


def means(rows):
    return dict(zip(METRICS, measures(rows).mean(axis=0).tolist()))


def analyze(items, baselines, draws=REPS):
    rows = pair_rows(items, baselines)
    rng = np.random.default_rng(SEED)
    src = [A.source(r["aid"]) for r in rows]
    act = [(r["track"], r["actor"], r["batch"]) for r in rows]
    weights = cluster_weights(src, draws, rng) * cluster_weights(act, draws, rng)
    def subset(state, track=None):
        keep = [j for j, r in enumerate(rows)
                if r["state"] == state and r["reviewed"] and (not track or r["track"] == track)]
        batch = [rows[j] for j in keep]
        w = weights[:, keep].astype(float)
        w = w[w.sum(axis=1) > 0]
        boot = (w @ measures(batch)) / w.sum(axis=1)[:, None]
        ci = dict(zip(METRICS, np.quantile(boot, [.025, .975], axis=0).T.tolist()))
        return dict(n=len(batch), texts=len({r["aid"] for r in batch}),
                    sender_sessions=len({src[j] for j in keep}), actor_batches=len({act[j] for j in keep}),
                    joint_n=sum(r["joint"] for r in batch), **means(batch), intervals=ci, valid_draws=len(w))

    cases = [r for r in rows if r["state"] == "nonpositive" and r["reviewed"]]
    by_text = defaultdict(list)
    for r in cases:
        by_text[r["aid"]].append(r)
    return dict(draws=draws, seed=SEED, flow=dict(Counter(
                    r["state"] + ("_complete" if r["reviewed"] else "_incomplete_review") for r in rows)),
                nonpositive=subset("nonpositive"), positive=subset("positive"),
                by_track={t: subset("nonpositive", t) for t in ("msg", "pad")},
                equal_text=means([means(values) for values in by_text.values()]),
                missing_reviews_filled=means([r for r in rows if r["state"] == "nonpositive"]),
                leave_one_actor_out={m: means([r for r in cases if r["actor"] != m]) for m in sorted(A.SUITE)},
                leave_one_sender_out={m: means([r for r in cases if A.source(r["aid"])[1] != m])
                                      for m in sorted({A.source(r["aid"])[1] for r in cases})})


def replay():
    return analyze(A.load(ROOT / "items.json"), A.load(ROOT / "baselines.json"))


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, allow_nan=False))
