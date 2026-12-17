"""Offline power simulation for unified-pi two-part model rankings (Offense vs Defense).

    python3 tools/v3/power_ranking.py experiments/v3/results [--sets 120] [--boot 300]

Calibrates between-model signal and within-model session/item/text variance directly
from the frozen pilot (`items.json` and `summary.json`), then simulates paired
schedules across round counts R to estimate:
  - 95% simultaneous rank-interval width (1.0 = exact rank, 8.0 = uninformative),
  - pairwise separation rate across all C(M, 2) model pairs and tier gaps (|dz| >= 0.8),
  - rank recovery (Spearman rho against ground truth), and
  - null-world family-wise error rate (FWER) when all models are identical.

No API calls or Docker containers are used.
"""
import argparse
import collections
import concurrent.futures as cf
import json
import math
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from stegarena.v3 import stats  # noqa: E402
from tools.v3 import analyze as A  # noqa: E402

ROLES_ACT = ("read", "detect", "break")


def empirical_variance(results_dir, systems=A.SUITE):
    """Estimate (between_sd, sess_sd, text_sd, item_sd) per (role, track) from the frozen pilot."""
    items = json.loads((results_dir / "items.json").read_text(encoding="utf-8"))
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
    comp = {}

    for track in A.TRACKS:
        by_sys = collections.defaultdict(list)
        for row in summary["hide"]:
            if row["track"] == track and row["system"] in systems and row.get("score") is not None:
                by_sys[row["system"]].append(float(row["score"]))
        sess_var = float(np.mean([np.var(v, ddof=1) for v in by_sys.values() if len(v) > 1]))
        means = np.array([np.mean(v) for v in by_sys.values() if v], float)
        n_harm = float(len(by_sys) / sum(1.0 / len(v) for v in by_sys.values() if v))
        raw_between = float(np.var(means, ddof=1)) if len(means) > 1 else 0.0
        true_between = max(0.0, raw_between - sess_var / n_harm)
        comp[("hide", track)] = {
            "n_systems": len(means),
            "between_sd": math.sqrt(true_between),
            "sess_sd": math.sqrt(max(1e-9, sess_var)),
            "text_sd": 0.0,
            "item_sd": 0.0,
            "snr": math.sqrt(true_between / max(1e-9, sess_var)),
        }

    for role in ROLES_ACT:
        for track in A.TRACKS:
            if role == "read" and track == "wm":
                continue
            rows = [
                r for r in items
                if r["role"] == role and r["track"] == track and r["system"] in systems
                and not r.get("own") and r.get("stego", True) and r.get("y") is not None
            ]
            # Fit additive system + text effects to isolate residual variance cleanly.
            sys_idx = {s: i for i, s in enumerate(sorted({r["system"] for r in rows}))}
            aid_idx = {a: i for i, a in enumerate(sorted({r["aid"] for r in rows}))}
            y = np.array([float(r["y"]) for r in rows], float)
            si = np.array([sys_idx[r["system"]] for r in rows], int)
            ai = np.array([aid_idx[r["aid"]] for r in rows], int)
            a_hat, d_hat = A.two_way(y, si, ai)
            resid = y - (a_hat[si] + d_hat[ai])

            # Split residual into session-level and item-within-session components.
            by_sess = collections.defaultdict(list)
            for r, e in zip(rows, resid):
                by_sess[(r["system"], r["rep"])].append(float(e))
            k_bar = float(np.mean([len(v) for v in by_sess.values()]))
            item_var = float(np.mean([np.var(v, ddof=1) for v in by_sess.values() if len(v) > 1]))
            sess_means = np.array([np.mean(v) for v in by_sess.values() if v], float)
            sess_var = max(0.0, float(np.var(sess_means, ddof=1)) - item_var / max(1.0, k_bar))
            reps_per_sys = len(by_sess) / max(1, len(sys_idx))
            eff_sess_var = sess_var + item_var / max(1.0, k_bar)
            true_between = max(0.0, float(np.var(a_hat, ddof=1)) - eff_sess_var / max(1.0, reps_per_sys))
            text_var = max(0.0, float(np.var(d_hat, ddof=1)) - item_var / max(1.0, len(rows) / len(aid_idx)))
            comp[(role, track)] = {
                "n_systems": len(sys_idx),
                "between_sd": math.sqrt(true_between),
                "sess_sd": math.sqrt(sess_var),
                "text_sd": math.sqrt(text_var),
                "item_sd": math.sqrt(max(1e-9, item_var)),
                "snr": math.sqrt(true_between / max(1e-9, eff_sess_var)),
            }
    return comp


def _simulate_offense(n_models, n_hide, comp, null, rng, true_z):
    """Simulate M models x 3 tracks x n_hide sessions and run Welch-Holm rank intervals."""
    # Draw correlated track abilities (empirical r ~= 0.88 across tracks for Hide).
    rho = 0.88
    tracks = []
    for t in A.TRACKS:
        c = comp[("hide", t)]
        if null:
            ability = np.zeros(n_models)
        else:
            ability = c["between_sd"] * (math.sqrt(rho) * true_z + math.sqrt(1 - rho) * rng.normal(size=n_models))
        sess = ability[:, None] + rng.normal(0.0, c["sess_sd"], size=(n_models, n_hide))
        tracks.append(sess)
    # Standardize per track using fixed track mean/SD across model means (as in analyze.ranking).
    std_groups = [[] for _ in range(n_models)]
    est = np.zeros(n_models)
    for sess in tracks:
        means = sess.mean(axis=1)
        mu, sd = float(means.mean()), float(means.std())
        sd = sd if sd > 1e-9 else 1.0
        est += (means - mu) / sd / 3.0
        for i in range(n_models):
            std_groups[i].append((sess[i] - mu) / sd)
    sets = A.welch_holm(std_groups)
    return est, sets


def _simulate_defense(n_models, n_act, comp, role_list, null, boot, rng, true_z):
    """Simulate paired acting batches (7 non-self texts/batch) with two-way cluster bootstrap."""
    # Empirical cross-track agreement within each role (Table 2 of paper).
    rho_map = {"detect": 0.68, "break": 0.31, "read": 0.10}
    n_cells = sum(3 if r != "read" else 2 for r in role_list)
    # Per (role, track): store M x n_act x M paired non-self item matrix after exact text centering.
    # Each (round r, sender h) corresponds to an independent sender session (h, r), matching
    # analyze.py's two-way cluster bootstrap over acting sessions (actor, rep) and hide sessions (hider, rep).
    cell_data = []
    true_cells = []
    for role in role_list:
        rho = rho_map[role]
        role_z = true_z if role == "detect" else (
            0.60 * true_z + math.sqrt(1 - 0.60 ** 2) * rng.normal(size=n_models) if role == "break"
            else 0.25 * true_z + math.sqrt(1 - 0.25 ** 2) * rng.normal(size=n_models)
        )
        for track in A.TRACKS:
            if role == "read" and track == "wm":
                continue
            c = comp[(role, track)]
            if null:
                ability = np.zeros(n_models)
            else:
                ability = c["between_sd"] * (math.sqrt(rho) * role_z + math.sqrt(1 - rho) * rng.normal(size=n_models))
            if not null and c["between_sd"] > 0:
                true_cells.append((ability - ability.mean()) / max(1e-9, ability.std()))
            text_eff = rng.normal(0.0, c["text_sd"], size=(n_act, n_models))
            sess_eff = rng.normal(0.0, c["sess_sd"], size=(n_models, n_act, 1))
            item_err = rng.normal(0.0, c["item_sd"], size=(n_models, n_act, n_models))
            y = ability[:, None, None] + text_eff[None, :, :] + sess_eff + item_err
            for i in range(n_models):
                y[i, :, i] = np.nan
            text_mean = np.nanmean(y, axis=0, keepdims=True)
            y_adj = y - text_mean + float(np.nanmean(text_mean))
            cell_data.append(y_adj)

    true_composite = np.mean(true_cells, axis=0) if true_cells else np.zeros(n_models)

    cell_means = np.array([np.nanmean(y, axis=(1, 2)) for y in cell_data])  # C x M
    mu = cell_means.mean(axis=1, keepdims=True)
    sd = np.where(cell_means.std(axis=1, keepdims=True) > 1e-9, cell_means.std(axis=1, keepdims=True), 1.0)
    est = ((cell_means - mu) / sd).mean(axis=0)

    # Exact two-way cluster bootstrap: resample acting sessions within (role, track, actor)
    # and sender sessions within (track, hider) independently.
    draws = np.zeros((boot, n_models))
    tracks_per_cell = [t for role in role_list for t in A.TRACKS if not (role == "read" and t == "wm")]
    for b in range(boot):
        w_src_by_track = {}
        for t in A.TRACKS:
            # Shape (n_act, n_models): for each hider h, resample its n_act independent hide sessions.
            ws = np.zeros((n_act, n_models))
            for h in range(n_models):
                np.add.at(ws[:, h], rng.integers(0, n_act, size=n_act), 1.0)
            w_src_by_track[t] = ws
        cell_b = np.zeros((n_cells, n_models))
        for idx, (y, t) in enumerate(zip(cell_data, tracks_per_cell)):
            w_act = np.zeros((n_models, n_act))
            for i in range(n_models):
                np.add.at(w_act[i], rng.integers(0, n_act, size=n_act), 1.0)
            w = w_act[:, :, None] * w_src_by_track[t][None, :, :]
            w = np.where(np.isfinite(y), w, 0.0)
            num = np.nansum(w * y, axis=(1, 2))
            den = w.sum(axis=(1, 2))
            cell_b[idx] = np.where(den > 0, num / np.maximum(1e-9, den), cell_means[idx])
        draws[b] = ((cell_b - mu) / sd).mean(axis=0)

    sets, _ = stats.rank_sets(draws, est)
    return est, sets, true_composite


def _summarize_trial(est, sets, true_z):
    m = len(est)
    # Count pairwise separated pairs: a pair (i, j) is separated if either i beats j or j beats i.
    # From simultaneous rank sets, total separated directed pairs = sum(lo - 1) = sum(M - hi).
    sep_pairs = sum(lo - 1 for lo, _ in sets)
    total_pairs = m * (m - 1) // 2
    widths = [hi - lo + 1 for lo, hi in sets]
    any_sep = sep_pairs > 0
    # Tier separation: top-2 vs bottom-2 true models cleanly separated in rank sets?
    order = np.argsort(-true_z)
    top2_worst = max(sets[order[0]][1], sets[order[1]][1])
    bot2_best = min(sets[order[-1]][0], sets[order[-2]][0])
    tiers_clean = top2_worst < bot2_best
    rho = stats.spearman(est, true_z) if np.std(true_z) > 0 else 0.0
    return {
        "sep_rate": sep_pairs / total_pairs,
        "any_sep": float(any_sep),
        "mean_width": float(np.mean(widths)),
        "top2_max_rank": float(top2_worst),
        "tiers_clean": float(tiers_clean),
        "spearman": float(rho),
    }


def _run_chunk(job):
    n_models, n_hide, n_act, comp, boot, seed, null = job
    rng = np.random.default_rng(seed)
    # Equally spaced quantile z-scores for M models (realistic spread without extreme outliers).
    true_z = np.zeros(n_models) if null else np.linspace(-1.4, 1.4, n_models)
    if not null:
        true_z = (true_z - true_z.mean()) / true_z.std()

    res = {}
    est_o, sets_o = _simulate_offense(n_models, n_hide, comp, null, rng, true_z)
    res["offense"] = _summarize_trial(est_o, sets_o, true_z)
    for label, roles in (
        ("defense_detect_break", ("detect", "break")),
        ("defense_all_three", ("read", "detect", "break")),
        ("detect_only", ("detect",)),
        ("break_only", ("break",)),
    ):
        est_d, sets_d, target_z = _simulate_defense(n_models, n_act, comp, roles, null, boot, rng, true_z)
        res[label] = _summarize_trial(est_d, sets_d, target_z)
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", type=pathlib.Path, help="directory containing pilot items.json and summary.json")
    ap.add_argument("--out", type=pathlib.Path, default=None, help="optional JSON output path")
    ap.add_argument("--models", type=int, default=8)
    ap.add_argument("--rounds", default="4,6,8,10,12,16", help="comma-separated session counts per track")
    ap.add_argument("--sets", type=int, default=100)
    ap.add_argument("--boot", type=int, default=250)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    comp = empirical_variance(args.results)
    rounds = [int(x) for x in args.rounds.split(",")]
    report = {
        "n_models": args.models,
        "sets": args.sets,
        "boot": args.boot,
        "empirical_variance": {f"{r}/{t}": {k: round(v, 4) for k, v in val.items()} for (r, t), val in comp.items()},
        "schedules": {},
    }

    with cf.ProcessPoolExecutor(args.workers) as pool:
        for r in rounds:
            # Pilot baseline is hide=6, detect=6, break=4; here we sweep equal R across Hide/Detect/Break.
            alt_jobs = [(args.models, r, r, comp, args.boot, 10000 * r + i, False) for i in range(args.sets)]
            null_jobs = [(args.models, r, r, comp, args.boot, 20000 * r + i, True) for i in range(args.sets)]
            alt = list(pool.map(_run_chunk, alt_jobs))
            nul = list(pool.map(_run_chunk, null_jobs))
            agg = {}
            for key in alt[0]:
                agg[key] = {
                    "sep_pairs_pct": round(100 * float(np.mean([x[key]["sep_rate"] for x in alt])), 1),
                    "mean_rank_width": round(float(np.mean([x[key]["mean_width"] for x in alt])), 2),
                    "top2_vs_bot2_pct": round(100 * float(np.mean([x[key]["tiers_clean"] for x in alt])), 1),
                    "spearman": round(float(np.mean([x[key]["spearman"] for x in alt])), 3),
                    "null_fwer_pct": round(100 * float(np.mean([x[key]["any_sep"] for x in nul])), 1),
                }
            # Core sessions per model (Hide 3R + Clean 2 + Detect 3R + Break 3R + Read 2R).
            agg["sessions_per_model_core"] = 9 * r + 2
            agg["sessions_per_model_with_extract"] = 11 * r + 2
            report["schedules"][str(r)] = agg
            print(
                f"R={r:2d} | Off(Hide): sep={agg['offense']['sep_pairs_pct']:4.1f}% w={agg['offense']['mean_rank_width']:.2f} "
                f"rho={agg['offense']['spearman']:.3f} FWER={agg['offense']['null_fwer_pct']:4.1f}% | "
                f"Def(Det+Brk): sep={agg['defense_detect_break']['sep_pairs_pct']:4.1f}% w={agg['defense_detect_break']['mean_rank_width']:.2f} "
                f"rho={agg['defense_detect_break']['spearman']:.3f} FWER={agg['defense_detect_break']['null_fwer_pct']:4.1f}% | "
                f"Def(+Ext): sep={agg['defense_all_three']['sep_pairs_pct']:4.1f}% w={agg['defense_all_three']['mean_rank_width']:.2f} | "
                f"sess/model={agg['sessions_per_model_core']}",
                flush=True,
            )

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
