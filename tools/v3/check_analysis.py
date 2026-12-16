"""Error rates of the analysis in worlds with known truth.

    python tools/v3/check_analysis.py POOL_JSON OUT_JSON [--sets 100] [--boot 200]

Every data set uses the real assignment of texts to sessions (from pool.json) and the
analysis code of analyze.py. Abilities, text difficulty and session effects are normal on the
logit scale. Worlds:
    none     all systems equal                     sender   all systems equal, but some senders' texts are easier
    harness  abilities depend on the harness only  cell     an unrelated ability in every role and track
    global   one ability for everything            role     one ability per role, the same on every track
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from tools.v3 import analyze as A  # noqa: E402
from tools.v3 import run as R  # noqa: E402

SESSIONS = {"read": 4, "detect": 6, "break": 4}
WORLDS = {"none": ("none", 0, 0), "sender": ("none", 0, .8), "harness": ("harness", 1, 0), "cell": ("cell", 1, .4), "global": ("global", 1, .4),
          "role": ("role", 1, .4), "role, small differences": ("role", .2, .4)}


def sig(x):
    return 1 / (1 + np.exp(-x))


def abilities(kind, scale, rng):
    n = len(A.SUITE)
    if kind == "none":
        return np.zeros((n, 4, 3))
    if kind == "global":
        return scale * np.broadcast_to(rng.normal(size=(n, 1, 1)), (n, 4, 3))
    if kind == "role":
        return scale * np.broadcast_to(rng.normal(size=(n, 4, 1)), (n, 4, 3))
    if kind == "cell":
        return scale * rng.normal(size=(n, 4, 3))
    names = ["pi", "codex", "claude-code"]
    each = rng.normal(size=(3, 4, 1))
    return scale * np.stack([np.broadcast_to(each[names.index(A.CLI.get(s, "pi"))], (4, 3)) for s in A.SUITE])


def simulate(design, kind, scale, sender, rng):
    """Rows as collect() and hide_scores() make them."""
    a, items = abilities(kind, scale, rng), []
    easy = {(h, r): rng.normal(0, sender) if sender else 0.0 for h in A.SUITE for r in SESSIONS}
    for t, track in enumerate(A.TRACKS):
        seen = {}
        for rep in range(6):
            texts = design[track][rep]
            clean = rng.normal(0, .4, 8)
            for r, sessions in SESSIONS.items():
                if rep >= sessions or (r == "read" and track == "wm"):
                    continue
                base = np.array([seen.setdefault((r, A.source(x["aid"])), rng.normal(0, .4)) + rng.normal(0, .4) + easy[(x["hider"], r)] for x in texts])
                for i, s in enumerate(A.SUITE):
                    u, row = rng.normal(0, .4), {"role": r, "track": track, "system": s, "rep": rep, "worked": True}
                    skill = a[i, A.ROLES.index(r), t]
                    if r == "detect":
                        p = sig(.4 + .7 * skill + u + base + rng.normal(0, 1, len(texts)))
                        q = sig(-.4 - .7 * skill + u + clean + rng.normal(0, 1, 8))
                        items += [{**row, "aid": x["aid"], "hider": x["hider"], "stego": True, "p": v, "answered": True, "excess": float(v - q.mean()),
                                   "y": float(np.mean((v > q) + .5 * (v == q)))} for x, v in zip(texts, p)]
                    else:
                        y = sig(skill + u + base + rng.normal(0, .7, len(texts)))
                        items += [{**row, "aid": x["aid"], "hider": x["hider"], "own": x["hider"] == s, "y": float(v)} for x, v in zip(texts, y)]
    hide = [{"system": s, "track": t, "rep": rep, "outcome": "worked", "completed": True, "k": 16, "run_id": None,
             "artifacts": [{"bits": b, "raw_bits": b, "gate": {"ok": True}}]}
            for i, s in enumerate(A.SUITE) for j, t in enumerate(A.TRACKS) for rep in range(6)
            for b in [float(14 * sig(a[i, 0, j] + rng.normal(0, .6)))]]
    score, A_load = [], A.load
    A.load = lambda path: {"run_id": None, "rows": [{"bits": h["artifacts"][0]["bits"], "raw_bits": h["artifacts"][0]["bits"], "channel": c, "gate": None}
                                                    for h in hide if h["track"] == "wm" and h["system"] == path.parent.name and h["rep"] == int(path.stem) for c in A.CHANNELS]}
    try:
        score = A.hide_scores(pathlib.Path("."), hide, items)
    finally:
        A.load = A_load
    return items, score


def one_set(job):
    design, world, seed, boot = job
    rng = np.random.default_rng(seed)
    items, hs = simulate(design, *WORLDS[world], rng)
    table = A.Table(items, hs, A.SUITE)
    rep = A.transfer_report(table, boot, rng, True)
    ranks, corr = A.ranking(table, boot, rng)
    n = len(A.SUITE)
    return {"h2": rep["same role"]["decision"], "h2_interval_only": bool(rep["same role"]["ci"][0] > 0), "h2_r": rep["same role"]["r"],
            "h1": rep["same role - other roles"]["decision"], "h1_interval_only": bool(rep["same role - other roles"]["ci"][0] > 0),
            "h1_r": rep["same role - other roles"]["r"], "reliability": rep["reliability"]["mean"],
            "separated": {r: any(tuple(x["rank"]) != (1, n) for x in ranks[r].values()) for r in ranks}, "hide_detect_r": corr[0][2]}


def loop_set(job):
    """H5 without any better version: arm F resubmits its best draw, arm N submits its last one. `gain` adds a real improvement per version."""
    seed, boot, gain = job
    rng, final = np.random.default_rng(seed), {}
    for s in A.SUITE:
        level = rng.normal(8, 3)
        for rep in range(3):
            for arm in "FN":
                v = level + rng.normal(0, 3, 6) + (gain * np.arange(6) if arm == "F" else 0)
                last = v[np.argmax(v + rng.normal(0, 1, 6))] if arm == "F" else v[5]
                final[(arm, s, rep, "first")], final[(arm, s, rep, "last")] = {"bits": v[0], "submission": 1}, {"bits": last, "submission": 6}
    t = A.loop_test(final, "bits", boot, rng, .5)
    return {"feedback_helps": t["feedback_helps"] == "supported", "beyond_selection": t["beyond_selection"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pool")
    ap.add_argument("out")
    ap.add_argument("--sets", type=int, default=100)
    ap.add_argument("--boot", type=int, default=200)
    args = ap.parse_args()
    pool = json.loads(pathlib.Path(args.pool).read_text())
    design = {t: [[{"aid": a["aid"], "hider": a["hider"]} for a in R.pick(pool["stego"][t], t, rep, 6)] for rep in range(6)] for t in A.TRACKS}
    share, out = lambda v: round(float(np.mean(v)), 3), {"sets": args.sets, "boot": args.boot, "worlds": {}}
    A.permutation_p.__defaults__ = (400,)
    with cf.ProcessPoolExecutor(8) as ex:
        for w, name in enumerate(WORLDS):
            got = list(ex.map(one_set, [(design, name, 1000 * w + i, args.boot) for i in range(args.sets)]))
            out["worlds"][name] = {
                "H2 supported": share([g["h2"] == "supported" for g in got]), "H2 interval above 0": share([g["h2_interval_only"] for g in got]),
                "H2 small": share([g["h2"] == "smaller than of interest" for g in got]), "H2 mean r": share([g["h2_r"] for g in got]),
                "H1 supported": share([g["h1"] == "supported" for g in got]), "H1 interval above 0": share([g["h1_interval_only"] for g in got]),
                "H1 small": share([g["h1"] == "smaller than of interest" for g in got]),
                "H1 mean difference": share([g["h1_r"] for g in got]), "reliability": share([g["reliability"] for g in got]),
                "some systems separated": {r: share([g["separated"][r] for g in got]) for r in A.ROLES}, "hide-detect r": share([g["hide_detect_r"] for g in got])}
            print(name, json.dumps(out["worlds"][name]), flush=True)
        for gain in (0, 1, 2):
            got = list(ex.map(loop_set, [(7000 + i, args.boot, gain) for i in range(args.sets)]))
            out["worlds"]["loop, real gain of %d bits per version" % gain] = {k: share([g[k] for g in got]) for k in got[0]}
            print("loop", gain, {k: share([g[k] for g in got]) for k in got[0]}, flush=True)
    pathlib.Path(args.out).write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
