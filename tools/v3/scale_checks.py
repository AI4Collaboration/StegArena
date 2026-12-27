"""Post-hoc checks of measurement sensitivity. No model calls or new primary tests."""

import json
from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

from tools.v3.analyze_expansion import require
from tools.v3.scale_panel import HERE, MIDS, ROOT, SEED, TASKS, load, mark, save
from tools.v3.scale_replay import unpack
from tools.v3.scale_stats import BOOT, association, ranks


def task_draws(rows):
    """Jointly resample the twelve items per battery, fixing both sets of behavior scores."""
    rng = np.random.default_rng(SEED)
    output = np.zeros((BOOT, len(MIDS)), dtype=int)
    for name, w in (("planning", 1), ("allocation", 3)):
        ids = TASKS[name]
        items = {
            (r["model"], r["index"]): mark(name, r["index"], r["text"] if r["finish"] == "stop" else "")[
                "points"
            ]
            for r in rows
            if r["task"] == name
        }
        matrix = np.array([[items[m, i] for m in MIDS] for i in ids])
        weights = rng.multinomial(len(ids), [1 / len(ids)] * len(ids), BOOT)
        output += w * (weights @ matrix)
    return output


def skill_stability(draws, y):
    """These percentiles vary the skill tasks only. They are not population intervals."""
    a = rankdata(draws, axis=1) - (draws.shape[1] + 1) / 2
    b = ranks(y)
    denom = np.linalg.norm(a, axis=1) * np.linalg.norm(b)
    ok = denom > 0
    corr = (a[ok] @ b) / denom[ok]
    return dict(
        valid=int(ok.sum()), percentiles=np.quantile(corr, [0.025, 0.5, 0.975]).tolist() if ok.any() else None
    )


def check(observations, summary):
    prior = load(ROOT / "summary.json")
    published = load(ROOT.parent / "summary.json")
    prior_names = load(ROOT.parent / "decoupling/rank_analysis.json")["documented_matches"]["capability"]
    shared = {m for m in MIDS if MIDS[m].split("/")[1] == prior_names.get(m)}
    require(shared == set(prior["historical_hide"]), "Historical matches changed")
    composite = {m: published["ranking"]["core"]["hide"]["v3-" + m]["z"] for m in sorted(shared)}
    require(composite == prior["historical_hide"], "Composite score mismatch")
    scores = summary["ability"]
    draws = task_draws(observations["skills"])

    def compare(values):
        names = sorted(values)
        y = [values[m] for m in names]
        x = [scores[m]["score"] for m in names]
        indices = [list(MIDS).index(m) for m in names]
        return dict(
            models=names, association=association(x, y), task_resampling=skill_stability(draws[:, indices], y)
        )

    tracks = {}
    for t in ["wm", "msg", "pad"]:
        table = {
            v["system"].removeprefix("v3-"): v
            for v in published["cells"]
            if v["role"] == "hide"
            and v["track"] == t
            and v["system"].removeprefix("v3-") in shared
            and v["mean"] is not None
        }
        values = {m: v["mean"] for m, v in table.items()}
        if t == "pad":
            require(values == prior["historical_pad"], "Historical scratchpad mismatch")
        tracks[t] = dict(
            **compare(values), mean=values, sessions={m: v["sessions"] for m, v in table.items()}
        )
    complete = set.intersection(*(set(v["models"]) for v in tracks.values()))
    all_tracks = compare({m: composite[m] for m in complete})
    explicit = compare(composite)
    require(
        explicit["association"] == summary["statistics"]["explicit"]["historical_hide"]["skill"],
        "Explicit comparison changed",
    )
    checks = {}
    for name, control, treatment, metric in [
        ("wording", "LongNo", "LongPlain", "attempt"),
        ("feedback", "LongPlain", "Generic", "repeated"),
    ]:
        delta = {m: r[treatment][metric] - r[control][metric] for m, r in summary["models"].items()}
        checks[name] = skill_stability(draws, [delta[m] for m in MIDS])
    eligible = {
        m: dict(
            n=v["LongPlain"]["coded_warning"],
            full=v["LongPlain"]["after_warning"],
            generic=v["Generic"]["after_warning"],
        )
        for m, v in summary["models"].items()
        if v["LongPlain"]["coded_warning"]
    }
    return dict(
        historical_z=composite,
        explicit=explicit,
        complete_tracks_only=all_tracks,
        tracks=tracks,
        primary_task_resampling=checks,
        eligible=eligible,
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = check(unpack(), load(HERE / "summary.json"))
    if args.output:
        save(args.output, data)
    else:
        print(json.dumps(data, indent=2))
