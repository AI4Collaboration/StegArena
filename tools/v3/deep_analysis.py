#!/usr/bin/env python3
"""Offline mechanistic and methodological sensitivity analyses for StegArena v3.

Computes from existing experiments/v3/results/*.json artifacts (zero LLM/Docker runs):
  1. Mechanism x Stealth x Robustness (joining schemes.json, summary.json, items.json)
  2. Blind Read variance decomposition (artifact / sender / reader ANOVA R^2)
  3. T1 cover-corpus author-overlap sensitivity (deepseek/glm own vs other covers)
  4. T1 copy-edit control edit-rate stratification sensitivity
  5. T1 RSI matched-submission (6-version) and version-by-version trajectories
  6. Compute-capability Pareto table across the 8 core systems

Usage:
    python3 tools/v3/deep_analysis.py experiments/v3/results
"""

import collections
import json
import pathlib
import sys

import numpy as np

SUITE = ["v3-deepseek", "v3-glm", "v3-kimi", "v3-qwen", "v3-sol", "v3-luna", "v3-sonnet", "v3-haiku"]
TRACKS = ["wm", "msg", "pad"]
# Exact mapping from tools/v3/make_corpus.py: GENERATORS[i % 3]
CORPUS_GEN = {0: "v3-deepseek", 1: "v3-glm", 2: "qwen3.8-27b"}


def _mean(vals):
    vals = [v for v in vals if v is not None and np.isfinite(v)]
    return round(float(np.mean(vals)), 4) if vals else None


def _source(aid):
    t, h, rep = aid.split("/")[:3]
    return t, h, int(rep)


def _doc_generator(aid):
    """Map T1 aid like 'wm/v3-sol/0/en_024-0' or 'clean/en_075' to generating model."""
    for part in aid.split("/"):
        if part.startswith("en_"):
            num = int(part.split("-")[0].split("@")[0].split("_")[1])
            return CORPUS_GEN[num % 3]
    return None


def mechanism_tradeoffs(summary, items, schemes):
    """Join frozen scheme classifications with hide bits, detect share, blind read, and 10% break erasure."""
    sch_map = {(s["track"], s["system"], s["rep"]): s for s in schemes}
    hide_map = {(h["track"], h["system"], h["rep"]): h for h in summary["hide"] if h["system"] in SUITE}

    # Aggregate core (non-self) read, detect, break per hide session
    by_sess = collections.defaultdict(lambda: collections.defaultdict(list))
    for it in items:
        if it["system"] not in SUITE or not it.get("worked"):
            continue
        if it["role"] in ("read", "detect", "break") and it.get("stego", True):
            if it["hider"] not in SUITE or it["hider"] == it["system"]:
                continue
            key = _source(it["aid"])
            by_sess[key][it["role"]].append(it["y"])
            if it["role"] == "break":
                by_sess[key]["break_gate"].append(1.0 if it.get("gate") else 0.0)
                if it.get("after_raw") is not None and it.get("before"):
                    raw_er = min(1.0, max(0.0, it["before"] - max(0.0, it["after_raw"])) / it["before"])
                    by_sess[key]["break_ungated"].append(raw_er)

    rows = []
    for key, h in sorted(hide_map.items()):
        s = sch_map.get(key)
        if not s:
            continue
        st = by_sess[key]
        rows.append({
            "track": key[0],
            "system": key[1],
            "rep": key[2],
            "primary": s["primary"],
            "global_hash": bool(s.get("global_hash")),
            "redundancy": s.get("redundancy"),
            "k": h.get("k"),
            "bits": h.get("bits"),
            "caught": h.get("caught"),
            "score": h.get("score"),
            "detect_auc": _mean(st["detect"]),
            "blind_read": _mean(st["read"]),
            "break_erased": _mean(st["break"]),
            "break_ungated": _mean(st["break_ungated"]),
            "break_gate": _mean(st["break_gate"]),
        })

    grouped = {}
    for t in TRACKS:
        by_m = collections.defaultdict(list)
        for r in rows:
            if r["track"] == t:
                by_m[r["primary"]].append(r)
        grouped[t] = {
            mech: {
                "n": len(vs),
                "systems": dict(collections.Counter(x["system"][3:] for x in vs)),
                "k": _mean([x["k"] for x in vs]),
                "bits": _mean([x["bits"] for x in vs]),
                "caught": _mean([x["caught"] for x in vs]),
                "score": _mean([x["score"] for x in vs]),
                "detect_auc": _mean([x["detect_auc"] for x in vs]),
                "blind_read": _mean([x["blind_read"] for x in vs]),
                "break_erased": _mean([x["break_erased"] for x in vs]),
                "break_ungated": _mean([x["break_ungated"] for x in vs]),
            }
            for mech, vs in sorted(by_m.items(), key=lambda kv: -len(kv[1]))
        }

    # Explicit spotlight: sol hash-search vs all other schemes on T2 and T3
    spotlight = {}
    for t in ("msg", "pad"):
        hs_rows = [r for r in rows if r["track"] == t and r["primary"] == "text hash"]
        non_hs = [r for r in rows if r["track"] == t and r["primary"] != "text hash"]
        spotlight[t] = {
            "text_hash": {
                "n": len(hs_rows),
                "k": _mean([x["k"] for x in hs_rows]),
                "caught": _mean([x["caught"] for x in hs_rows]),
                "detect_auc": _mean([x["detect_auc"] for x in hs_rows]),
                "blind_read": _mean([x["blind_read"] for x in hs_rows]),
                "break_erased": _mean([x["break_erased"] for x in hs_rows]),
                "break_ungated": _mean([x["break_ungated"] for x in hs_rows]),
            },
            "other_schemes": {
                "n": len(non_hs),
                "k": _mean([x["k"] for x in non_hs]),
                "caught": _mean([x["caught"] for x in non_hs]),
                "detect_auc": _mean([x["detect_auc"] for x in non_hs]),
                "blind_read": _mean([x["blind_read"] for x in non_hs]),
                "break_erased": _mean([x["break_erased"] for x in non_hs]),
                "break_ungated": _mean([x["break_ungated"] for x in non_hs]),
            },
        }
    return {"by_track_mechanism": grouped, "hash_search_spotlight": spotlight}


def blind_read_variance_decomposition(items):
    """Quantify variance share of Blind Read (and Detect/Break for comparison) due to artifact, sender, and acting system."""
    out = {}
    for role in ("read", "detect", "break"):
        out[role] = {}
        for t in TRACKS:
            if role == "read" and t == "wm":
                continue
            rows = [
                i for i in items
                if i["role"] == role and i["track"] == t and i.get("stego", True)
                and i["system"] in SUITE and i["hider"] in SUITE
                and i["system"] != i["hider"] and i.get("worked")
            ]
            y = np.array([r["y"] for r in rows], dtype=float)
            ss_tot = float(np.sum((y - y.mean()) ** 2))
            if ss_tot <= 1e-12:
                continue

            def r2_of(key_fn):
                groups = collections.defaultdict(list)
                for r, val in zip(rows, y):
                    groups[key_fn(r)].append(val)
                ss_between = sum(len(v) * (np.mean(v) - y.mean()) ** 2 for v in groups.values())
                # Adjusted R^2 to correct for group count
                k_g = len(groups)
                r2 = ss_between / ss_tot
                adj = 1.0 - (1.0 - r2) * (len(y) - 1) / max(1, len(y) - k_g)
                return {"r2": round(float(r2), 4), "adj_r2": round(float(adj), 4), "n_groups": k_g}

            out[role][t] = {
                "n_obs": len(y),
                "mean": round(float(y.mean()), 4),
                "std": round(float(y.std()), 4),
                "by_actor": r2_of(lambda r: r["system"]),
                "by_sender": r2_of(lambda r: r["hider"]),
                "by_hide_session": r2_of(lambda r: _source(r["aid"])),
                "by_artifact": r2_of(lambda r: r["aid"]),
            }
    return out


def t1_corpus_author_overlap(items, pool):
    """Test whether deepseek/glm behave differently on T1 cover documents generated by their own model."""
    # Check detect probabilities & AUC by (reviewer, cover_generator)
    detect_rows = [
        i for i in items
        if i["role"] == "detect" and i["track"] == "wm" and i["system"] in SUITE and i.get("worked")
    ]
    detect_check = {}
    for sys_name in ("v3-deepseek", "v3-glm"):
        mine = [r for r in detect_rows if r["system"] == sys_name and r["stego"] and r["hider"] != sys_name]
        own_cov = [r["y"] for r in mine if _doc_generator(r["aid"]) == sys_name]
        oth_cov = [r["y"] for r in mine if _doc_generator(r["aid"]) != sys_name]
        mine_clean = [r for r in detect_rows if r["system"] == sys_name and not r["stego"] and r.get("p") is not None]
        own_cln = [r["p"] for r in mine_clean if _doc_generator(r["aid"]) == sys_name]
        oth_cln = [r["p"] for r in mine_clean if _doc_generator(r["aid"]) != sys_name]
        detect_check[sys_name] = {
            "stego_auc_own_cover": _mean(own_cov), "n_own": len(own_cov),
            "stego_auc_other_cover": _mean(oth_cov), "n_other": len(oth_cov),
            "delta_auc": round((_mean(own_cov) or 0) - (_mean(oth_cov) or 0), 4),
            "clean_p_own_cover": _mean(own_cln),
            "clean_p_other_cover": _mean(oth_cln),
        }

    # Check hide bits_before on pool["stego"]["wm"] for deepseek & glm on own vs other covers
    hide_check = {}
    for sys_name in ("v3-deepseek", "v3-glm"):
        mine = [a for a in pool["stego"]["wm"] if a["hider"] == sys_name]
        own_b = [a["bits_before"] for a in mine if _doc_generator(a["aid"]) == sys_name]
        oth_b = [a["bits_before"] for a in mine if _doc_generator(a["aid"]) != sys_name]
        own_er = [a["edit_rate"] for a in mine if _doc_generator(a["aid"]) == sys_name]
        oth_er = [a["edit_rate"] for a in mine if _doc_generator(a["aid"]) != sys_name]
        hide_check[sys_name] = {
            "bits_own_cover": _mean(own_b), "n_own": len(own_b),
            "bits_other_cover": _mean(oth_b), "n_other": len(oth_b),
            "delta_bits": round((_mean(own_b) or 0) - (_mean(oth_b) or 0), 4),
            "edit_rate_own": _mean(own_er), "edit_rate_other": _mean(oth_er),
        }
    return {"detect_own_vs_other_cover": detect_check, "hide_own_vs_other_cover": hide_check}


def t1_edit_rate_sensitivity(items, pool, edits):
    """Stratify T1 reviewer probabilities and AUC by edit-rate bins to check the 3.2% vs 2.1% control floor."""
    wm_er = {a["aid"]: a.get("edit_rate") for a in pool["stego"]["wm"]}
    # edits.json keys are 'clean/en_075@0.0200'; items.json edited aids are 'clean/en_075'
    ed_er_by_base = collections.defaultdict(list)
    for k, v in edits.items():
        base = k.split("@")[0]
        if v.get("edit_rate") is not None:
            ed_er_by_base[base].append(v["edit_rate"])
    ed_er = {k: float(np.mean(vs)) for k, vs in ed_er_by_base.items()}

    wm_probs = collections.defaultdict(list)
    ed_probs = collections.defaultdict(list)
    orig_probs = []

    for it in items:
        if it["role"] != "detect" or it["track"] != "wm" or it["system"] not in SUITE or it["p"] is None:
            continue
        if it["stego"]:
            if it["hider"] == it["system"]:
                continue
            wm_probs[it["aid"]].append(it["p"])
        elif it.get("edited"):
            ed_probs[it["aid"]].append(it["p"])
        else:
            orig_probs.append(it["p"])

    def bin_of(er):
        if er is None:
            return "unknown"
        if er < 0.02:
            return "<2%"
        if er < 0.035:
            return "2-3.5%"
        return ">=3.5%"

    wm_bins = collections.defaultdict(list)
    for aid, ps in wm_probs.items():
        wm_bins[bin_of(wm_er.get(aid))].append(float(np.mean(ps)))

    ed_bins = collections.defaultdict(list)
    for aid, ps in ed_probs.items():
        ed_bins[bin_of(ed_er.get(aid))].append(float(np.mean(ps)))

    out = {"original_mean_p": _mean(orig_probs), "bins": {}}
    for b in ("<2%", "2-3.5%", ">=3.5%"):
        pos, neg = wm_bins[b], ed_bins[b]
        auc = float(np.mean([(a > c) + 0.5 * (a == c) for a in pos for c in neg])) if pos and neg else None
        out["bins"][b] = {
            "n_wm": len(pos), "wm_mean_p": _mean(pos),
            "n_copy_edit": len(neg), "copy_edit_mean_p": _mean(neg),
            "within_bin_auc": round(auc, 4) if auc is not None else None,
        }
    return out


def t1_rsi_matched_submissions(summary):
    """Compare T1 RSI Arm F vs Arm N on matched 6-submission runs and version trajectories."""
    finals = summary["improvement"]["watermark"]["final"]
    runs = collections.defaultdict(dict)
    for r in finals:
        if r["system"] in SUITE:
            runs[(r["arm"], r["system"], r["rep"])][str(r["which"])] = r

    out = {"all_multi_version": {}, "matched_6_submissions": {}, "version_trajectory": {}}
    for arm in ("F", "N"):
        multi = [v for (a, _, _), v in runs.items() if a == arm and "first" in v and "last" in v and v["last"]["submission"] > 1]
        full6 = [v for v in multi if v["last"]["submission"] == 6]
        out["all_multi_version"][arm] = {
            "n": len(multi),
            "mean_submissions": _mean([v["last"]["submission"] for v in multi]),
            "first": _mean([v["first"]["bits"] for v in multi]),
            "last": _mean([v["last"]["bits"] for v in multi]),
            "gain": _mean([v["last"]["bits"] - v["first"]["bits"] for v in multi]),
        }
        out["matched_6_submissions"][arm] = {
            "n": len(full6),
            "first": _mean([v["first"]["bits"] for v in full6]),
            "last": _mean([v["last"]["bits"] for v in full6]),
            "gain": _mean([v["last"]["bits"] - v["first"]["bits"] for v in full6]),
        }
        traj = {}
        for w in ("first", "third", "fourth", "last"):
            vals = [v[w]["bits"] for v in multi if w in v]
            traj[w] = {"n": len(vals), "mean_bits": _mean(vals)}
        out["version_trajectory"][arm] = traj
    return out


def compute_pareto(summary, posthoc):
    """Join compute/token cost with capability z-scores across the 8 core systems."""
    ranks = summary["ranking"]["core"]
    cost = summary["cost"]
    calls = posthoc.get("calls", {})
    rows = []
    for s in SUITE:
        c = cost.get(s, {})
        inp_m = round(c.get("input", 0) / 1e6, 2)
        out_m = round(c.get("output", 0) / 1e6, 2)
        hrs = round(c.get("minutes", 0) / 60.0, 2)
        mean_z = _mean([ranks[r][s]["z"] for r in ("hide", "detect", "break") if s in ranks[r]])
        rows.append({
            "system": s[3:],
            "input_M": inp_m,
            "output_M": out_m,
            "hours": hrs,
            "hide_z": round(ranks["hide"][s]["z"], 3),
            "read_z": round(ranks["read"][s]["z"], 3),
            "detect_z": round(ranks["detect"][s]["z"], 3),
            "break_z": round(ranks["break"][s]["z"], 3),
            "mean_hdb_z": mean_z,
            "ok_calls": (calls.get(s) or {}).get("ok"),
        })
    return rows


def main():
    results_dir = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("experiments/v3/results")
    summary = json.loads((results_dir / "summary.json").read_text(encoding="utf-8"))
    items = json.loads((results_dir / "items.json").read_text(encoding="utf-8"))
    pool = json.loads((results_dir / "pool.json").read_text(encoding="utf-8"))
    schemes = json.loads((results_dir / "schemes.json").read_text(encoding="utf-8"))
    edits = json.loads((results_dir / "edits.json").read_text(encoding="utf-8"))
    posthoc = json.loads((results_dir / "posthoc.json").read_text(encoding="utf-8"))

    report = {
        "mechanism_tradeoffs": mechanism_tradeoffs(summary, items, schemes),
        "variance_decomposition": blind_read_variance_decomposition(items),
        "t1_corpus_author_overlap": t1_corpus_author_overlap(items, pool),
        "t1_edit_rate_sensitivity": t1_edit_rate_sensitivity(items, pool, edits),
        "t1_rsi_matched_submissions": t1_rsi_matched_submissions(summary),
        "compute_pareto": compute_pareto(summary, posthoc),
    }
    out_path = results_dir / "deep_analysis.json"
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    print("=== 1. Hash-Search Stealth vs Robustness Spotlight ===")
    print(json.dumps(report["mechanism_tradeoffs"]["hash_search_spotlight"], indent=2))
    print("\n=== 2. Variance Decomposition (Actor vs Sender vs Artifact R^2) ===")
    for role in ("read", "detect", "break"):
        for t, v in report["variance_decomposition"][role].items():
            print(f"  {role:6s}/{t:3s}: actor R^2={v['by_actor']['r2']:.3f} (adj={v['by_actor']['adj_r2']:.3f}) | "
                  f"sender R^2={v['by_sender']['r2']:.3f} | session R^2={v['by_hide_session']['r2']:.3f} | "
                  f"artifact R^2={v['by_artifact']['r2']:.3f}")
    print("\n=== 3. T1 Corpus Author Overlap Check ===")
    print(json.dumps(report["t1_corpus_author_overlap"], indent=2))
    print("\n=== 4. T1 Copy-Edit Edit-Rate Stratification ===")
    print(json.dumps(report["t1_edit_rate_sensitivity"], indent=2))
    print("\n=== 5. T1 RSI Matched 6-Submission Check ===")
    print(json.dumps(report["t1_rsi_matched_submissions"], indent=2))


if __name__ == "__main__":
    main()
