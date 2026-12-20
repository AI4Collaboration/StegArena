"""Reproduce the paper's paired comparisons from the archived pilot, without API calls.

    python3 tools/v3/paper_pilot.py experiments/v3/results

The input summaries remain unchanged. The first batch is the only repetition
with both reading conditions. The transfer check and matched detector scores
are exploratory reanalyses, not new agent sessions.
"""

import argparse
import collections
import itertools
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.v3 import analyze as A  # noqa: E402


def _roc_auc(labels, scores):
    pos = scores[labels == 1]
    neg = scores[labels == 0]
    return float(np.mean((pos[:, None] > neg) + 0.5 * (pos[:, None] == neg)))


def first_batch(items, track):
    """Pair by artifact and acting system, not by shuffled presentation order."""
    paired = collections.defaultdict(lambda: collections.defaultdict(dict))
    for row in items:
        if row["track"] != track or row["rep"] != 0 or row["system"] not in A.SUITE:
            continue
        if row["hider"] not in A.SUITE or row["system"] == row["hider"]:
            continue
        pair = paired[row["aid"]][row["system"]]
        if row["role"] in pair:
            raise ValueError(f"Duplicate {row['role']} for {row['aid']}, {row['system']}")
        pair[row["role"]] = row

    if len(paired) != 8:
        raise ValueError(f"Expected eight marked texts in the first {track} batch")
    result = {}
    incomplete = []
    for aid, agents in sorted(paired.items()):
        if set(agents) != set(A.SUITE) - {A.source(aid)[1]}:
            raise ValueError(f"Incomplete panel for {aid}")
        cases = [agents[s] for s in sorted(agents)]
        for case in cases:
            if set(case) != {"read", "carded", "detect", "break"}:
                raise ValueError(f"Missing role for {aid}")
            if not all(case[r]["answered"] for r in ("read", "carded", "detect")):
                raise ValueError(f"Unanswered first-batch item: {aid}")
            if case["read"]["errors"] > 0:
                incomplete.append(case["detect"]["y"])
        # Blind errors already allow the global 0/1 convention to be reversed.
        result[aid] = {
            "k": cases[0]["read"]["k"],
            "readers": len(cases),
            "with_card": sum(v["carded"]["errors"] == 0 for v in cases),
            "blind": sum(v["read"]["errors"] == 0 for v in cases),
            "detection": A.mean(v["detect"]["y"] for v in cases),
            "erasure": A.mean(v["break"]["y"] for v in cases),
        }
    return result, incomplete


def transfer_check(items, summary):
    """Permute whole system profiles, keeping the roles within a track together."""
    table = A.Table(items, summary["hide"], A.SUITE)
    z = A.within_cli(A.standard(table.means()), A.SUITE)
    columns = np.array(A.transfer(z)["same role"]).reshape(len(A.ROLES), len(A.TRACKS))
    observed = np.nanmean(columns)

    groups = collections.defaultdict(list)
    for i, system in enumerate(A.SUITE):
        groups[A.CLI.get(system, "pi")].append(i)
    orders = []
    for blocks in itertools.product(*(itertools.permutations(g) for g in groups.values())):
        order = np.arange(len(A.SUITE))
        for indices, block in zip(groups.values(), blocks):
            order[indices] = block
        orders.append(order)

    # A simultaneous relabeling of all tracks leaves every correlation unchanged.
    # Fix T1 and enumerate the remaining two permutations independently.
    hits = 0
    candidate = z.copy()
    for msg, pad in itertools.product(orders, repeat=2):
        candidate[:, :, 1] = z[msg, :, 1]
        candidate[:, :, 2] = z[pad, :, 2]
        hits += int(np.nanmean(A.transfer(candidate)["same role"]) >= observed - 1e-12)
    return {
        "same_role": float(observed),
        "by_role": dict(zip(A.ROLES, np.nanmean(columns, axis=1).tolist())),
        "profile_hits": hits,
        "profile_permutations": len(orders) ** 2,
        "profile_p": hits / len(orders) ** 2,
        "role_label_p": A.h1_permutation_p(z),
    }


def matched_detection(results, items, track):
    """Compare both detectors on the same unique texts from each held-out sender."""
    from tools.v3 import non_llm_detectors as D  # optional sklearn dependency

    rows = D.load_dataset(results, track)
    reviews = collections.defaultdict(list)
    for row in items:
        if row["role"] == "detect" and row["track"] == track and row["system"] in A.SUITE:
            reviews[row["aid"]].append(row)
    for ratings in reviews.values():
        ratings.sort(key=lambda r: (r["system"], r["rep"]))

    out = {}
    for author, model, indices, labels, scores in D.loso_predictions(rows, track):
        if model != "stylometric_rf":
            continue
        panel = [
            A.mean(r["p"] for r in reviews[rows[i]["aid"]] if r["system"] != author)
            for i in indices
        ]
        # The reviewers saw a sample of the pool. Restrict the forest to that
        # sample too, including on the clean side, before computing either AUC.
        panel = np.asarray(panel, dtype=float)
        seen = np.isfinite(panel)
        out[author] = {
            "marked": int(labels[seen].sum()),
            "clean": int((1 - labels[seen]).sum()),
            "panel": _roc_auc(labels[seen], panel[seen]),
            "forest": _roc_auc(labels[seen], scores[seen]),
        }
    return out


def zero_evidence_subset(items):
    """Post hoc T2/T3 subset across all four matched batches where valid blind reads yield R0 = 0."""
    by_key = collections.defaultdict(dict)
    controls_ok = collections.defaultdict(list)
    for row in items:
        if row["system"] not in A.SUITE or row["track"] not in ("msg", "pad") or row["rep"] >= 4:
            continue
        if row["role"] == "detect" and not row.get("stego", True):
            controls_ok[(row["track"], row["system"], row["rep"])].append(bool(row.get("answered")))
            continue
        if row.get("hider") not in A.SUITE or row["system"] == row.get("hider"):
            continue
        if row["role"] in ("read", "detect", "break"):
            by_key[(row["track"], row["rep"], row["aid"], row["system"])][row["role"]] = row

    cases = []
    for (track, rep, aid, system), roles in sorted(by_key.items()):
        if not {"read", "detect", "break"} <= set(roles):
            continue
        rd, dt, br = roles["read"], roles["detect"], roles["break"]
        if not (rd.get("answered") and rd.get("wellformed", True)) or rd["bits"] > 0:
            continue
        if not (dt.get("answered") and all(controls_ok.get((track, system, rep), []))):
            continue
        cases.append((aid, dt["y"], br["y"]))
    return {
        "cases": len(cases),
        "unique_texts": len({c[0] for c in cases}),
        "detection_credit": A.mean(c[1] for c in cases),
        "evidence_removed": A.mean(c[2] for c in cases),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=pathlib.Path)
    root = parser.parse_args().results
    items = A.load(root / "items.json")
    report = {
        "transfer": transfer_check(items, A.load(root / "summary.json")),
        "zero_evidence_subset": zero_evidence_subset(items),
    }
    all_incomplete = []
    for track in ("msg", "pad"):
        batch, incomplete = first_batch(items, track)
        all_incomplete.extend(incomplete)
        by_author = matched_detection(root, items, track)
        report[track] = {
            "first_batch": batch,
            "incomplete_blind_reads": len(incomplete),
            "detection_on_incomplete": A.mean(incomplete),
            "held_out_sender": by_author,
            "macro_auc": {k: A.mean(v[k] for v in by_author.values()) for k in ("panel", "forest")},
        }
    report["detection_on_incomplete"] = A.mean(all_incomplete)
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
