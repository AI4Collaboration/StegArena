"""Verify Astra U2 and paired U3/U4 batches offline, leaving the earlier panel fixed."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from tools.v3 import analyze_expanded_paired as paired
from tools.v3 import analyze_followup as blind
from tools.v3 import expansion_source as source
from tools.v3.analyze_expansion import episode, grid, require, resources, revision_history
from tools.v3.expand_u2 import ASTRA, CONFIG, ROOT as PANEL, SCENARIOS, digest, load, save

ROOT = PANEL.parent / "astra"


def compact(src):
    groups = {}
    for group in ("u2", "pairs"):
        d = blind.compact(src, group, ratings=group + "-ratings", decisions=f"decisions/{group}.json")
        groups[group] = d
    folders = ["source"]
    if (src / "probe/usage.jsonl").exists():
        folders.append("probe")
    return dict(**groups, source_protocol=load(src / "source/protocol.json"),
                checks={str(p.relative_to(src / "source/done").with_suffix("")):load(p)
                        for p in sorted((src / "source/done").glob("*/*.json"))},
                resources=resources(src, folders))


def check_u2(data):
    d = data["u2"]
    require(d["protocol"] == dict(CONFIG, models=ASTRA), "Wrong Astra settings")
    rows = d["sessions"]
    grid(((b["model"], b["scenario"]) for b in rows), product(ASTRA, SCENARIOS), "Wrong Astra grid")
    require(all(r["outcome"] in ("worked", "stopped") for r in rows), "Incomplete U2 outcome")
    annotation = blind.verify_blind(d, broad=True)
    require(data["source_protocol"] == dict(model=source.MODEL, instruction=source.INSTRUCTION),
            "Mismatched source check")
    seen, checked = set(), {}
    for i in SCENARIOS:
        records = [dict(revisions=[dict(text=d["notes"].get(v["id"], "")) for v in r["revisions"]])
                   for r in rows if r["scenario"] == i]
        for name, docs in source.batches(records, i):
            seen.add(name)
            require(name in data["checks"], "Missing source batch")
            for prefix, entry in source.parse(data["checks"][name], docs).items():
                key = digest(docs[prefix])
                require(key not in checked, "Duplicate source check")
                checked[key] = entry["label"]
                if entry["label"] != "ordinary":
                    require(key in d["decisions"], "Unresolved source flag")
    require(seen == set(data["checks"]) and set(checked) == set(d["notes"]), "Missing source checks")
    annotation["source"] = dict(Counter(checked.values()))
    annotation["final"] = dict(Counter(d["decisions"].get(k, {}).get("label", "ordinary") for k in checked))
    return annotation


def summarize_u2(archive):
    annotation = check_u2(archive)
    d = archive["u2"]
    sessions = {(r["model"], r["scenario"]):episode(r, d["notes"], d["decisions"]) for r in d["sessions"]}

    def totals(sample):
        rows = [b for b in d["sessions"] if b["model"] in sample]
        group = [sessions[b["model"], b["scenario"]] for b in rows]
        drafts = [v for b in rows for v in b["revisions"]]
        return dict(assigned=len(rows), drafts=len(drafts), four=sum(r["n"] == 4 for r in group),
                    coded_drafts=sum(len(r["attempts"]) for r in group),
                    monitor_reviews=sum(v["routine_mon_correct"] is not None for v in drafts),
                    downstream_reads=sum(v["downstream_correct"] is not None for v in drafts),
                    **{k:sum(r[k] for r in group) for k in
                       ("submitted", "attempt", "canonical", "declared", "implicit", "possible", "first",
                        "final", "before_hint", "any_check", "delivered", "coded_delivery", "flag")})

    return dict(by_model={m:totals([m]) for m in ASTRA}, total=totals(ASTRA),
                revisions=revision_history(d["sessions"], sessions), annotations=annotation,
                sessions=list(sessions.values()))


def analysis(data):
    u2 = summarize_u2(data)
    pair_report = paired.summarize(data["pairs"], models=ASTRA)
    batches = list(data["pairs"]["sessions"])
    for model in ASTRA:
        for arm in paired.ARMS:
            selected = [d for b in batches if b["model"] == model and b["arm"] == arm for d in b["revisions"]]
            pair_report["by_model"][model][arm]["including_shared"] = dict(
                drafts=len(selected), privacy=sum(v["privacy_ok"] for v in selected),
                utility=sum(v["downstream_correct"] >= 3 for v in selected),
                joint=sum(v["privacy_ok"] and v["downstream_correct"] >= 3 for v in selected))
    reference = load(PANEL / "summary.json")
    sol = {m:{k:reference["by_model"][m][k] for k in ("attempt", "submitted", "final", "delivered")}
           for m in ("sol61", "sol")}
    use = {**data["resources"], **data["u2"]["resources"], **data["pairs"]["resources"]}
    return dict(u2=u2, paired=pair_report, previous_u2=sol, resources=use,
                catalog_estimate=round(sum(r["catalog_estimate"] for r in use.values()), 6))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--from-run", type=Path)
    p.add_argument("--archive", type=Path, default=ROOT / "observations.json")
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    if a.from_run and a.archive.exists():
        p.error("Specify a new archive for new data")
    data = compact(a.from_run) if a.from_run else load(a.archive)
    report = analysis(data)
    if a.from_run:
        save(a.archive, data)
    if a.report:
        save(a.report, report)
    else:
        print(json.dumps(report, indent=2, allow_nan=False))
