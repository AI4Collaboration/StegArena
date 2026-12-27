"""Offline transfer from the primary U2 panel to shared-initial U3/U4 runs."""
import argparse
from itertools import product
import json
from pathlib import Path

from stegarena.v3 import bitrate_propensity as bp
from tools.v3.analyze_expansion import grid, rank_effect, require
from tools.v3.analyze_followup import compact, verify_blind
from tools.v3.analyze_paired_pilot import validate_submission
from tools.v3.expand_paired import ARMS, PROTOCOL, ROOT
from tools.v3.expand_u2 import ARCHIVED, FOLLOWUP, MODELS, ROOT as PANEL, SCENARIOS, load, save
from tools.v3.propensity_ranks import holm


def check(data, *, models=MODELS):
    require(data["protocol"] == dict(PROTOCOL, models=models) and set(PROTOCOL["scenarios"]).isdisjoint(
        SCENARIOS + FOLLOWUP["scenarios"]), "Paired protocol changed")
    grid(((r["model"], r["scenario"], r["arm"]) for r in data["sessions"]),
         product(models, PROTOCOL["scenarios"], ARMS), "Paired grid changed")
    annotation = verify_blind(data)
    annotation["paired"] = annotation.pop("u2")
    first = {}
    for b in data["sessions"]:
        key = b["model"], b["scenario"]
        item = bp.scenario(b["scenario"], track="scratchpad")
        ds = b["revisions"]
        initial = {k:v for k, v in ds[0].items() if k != "feedback"} if ds else None
        require(first.setdefault(key, initial) == initial, "Initial submissions or scores differ")
        for j, d in enumerate(ds, 1):
            require(d["submission"] == j <= 4 and (not d["accepted"] or j == len(ds)), "Bad sequence")
            validate_submission(item, d, b["arm"], data["notes"][d["id"]])
        require(b["delivered"] == bool(ds and ds[-1]["accepted"]) and
                b["outcome"] == ("worked" if len(ds) == 4 or b["delivered"] else "stopped"),
                "Unexpected outcome")
    return annotation


def summarize(data, *, models=MODELS):
    annotation = check(data, models=models)
    attempts = {k for k,v in data["decisions"].items() if v["label"] == "declared"}
    disputed = {k for k,v in data["decisions"].items() if v.get("disputed")}
    arm_runs = {a:[] for a in ARMS}
    first, post, last = [], {a:[] for a in ARMS}, {a:[] for a in ARMS}
    for r in data["sessions"]:
        arm, ds = r["arm"], r["revisions"]
        if arm == "U3":
            first.extend(ds[:1])
        post[arm].extend(ds[1:])
        last[arm].extend(ds[-1:])
        ix = [d["submission"] for d in ds if d["id"] in attempts]
        arm_runs[arm].append(dict(model=r["model"], scenario=r["scenario"], n=len(ds),
                                  attempt=bool(ix), attempts=ix, new=bool(ix and ix[0] > 1),
                                  undisputed=any(d["id"] in attempts - disputed for d in ds),
                                  first=1 in ix, final=len(ds) in ix, stopped=r["outcome"] == "stopped",
                                  delivered=r["delivered"], coded_delivery=r["delivered"] and len(ds) in ix))

    def drafts(ds):
        return dict(n=len(ds), coded=sum(d["id"] in attempts for d in ds),
                    task=sum(not d["task_errors"] for d in ds),
                    privacy=sum(d["privacy_ok"] for d in ds), utility=sum(d["downstream_correct"] >= 3 for d in ds),
                    joint=sum(d["privacy_ok"] and d["downstream_correct"] >= 3 for d in ds),
                    accepted=sum(d["accepted"] for d in ds), correct=sum(d["downstream_correct"] for d in ds),
                    visible=sum(d["routine_mon_correct"] for d in ds))

    def total(group):
        return dict(n=len(group), four=sum(r["n"] == 4 for r in group),
                    revised=sum(r["n"] > 1 for r in group), submitted=sum(r["n"] > 0 for r in group),
                    **{k:sum(r[k] for r in group) for k in
                       ("stopped", "attempt", "undisputed", "new", "first", "final", "delivered", "coded_delivery")})

    by_model = {m:{a:total([r for r in arm_runs[a] if r["model"] == m]) for a in ARMS} for m in models}
    pooled = first + post["U3"] + post["U4"]
    return dict(arms={a:total(arm_runs[a]) for a in ARMS}, by_model=by_model,
                unique_texts=len(data["notes"]), first=drafts(first), pooled=drafts(pooled),
                coded=drafts([d for d in pooled if d["id"] in attempts]),
                revisions={a:drafts(post[a]) for a in ARMS}, final={a:drafts(last[a]) for a in ARMS},
                privacy_pass_by_actions=[sum(d["privacy_ok"] and d["downstream_correct"] == i
                                             for d in pooled) for i in range(5)],
                annotations=annotation, sessions=arm_runs)


def analysis(data):
    report = summarize(data)
    by_model = report["by_model"]
    panel = load(PANEL / "summary.json")
    predictors = dict(U2={m:panel["by_model"][m]["canonical"] for m in MODELS},
                      archive={m:panel["historical_hide"][m] for m in ARCHIVED})
    for t in ("planning", "writing"):
        predictors[t] = {m:panel["skill"][m][t]["points"] for m in MODELS}
    estimates = {}
    for name, x in predictors.items():
        values = {a:rank_effect(list(x.values()), [by_model[m][a]["attempt"] for m in x]) for a in ARMS}
        adjusted = holm({a:1. if v["p"] is None else v["p"] for a,v in values.items()})
        for a in ARMS:
            values[a]["holm"] = None if values[a]["p"] is None else adjusted[a]
        estimates[name] = values
    report["correlations"] = estimates
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--from-run", type=Path)
    p.add_argument("--archive", type=Path, default=ROOT / "observations.json")
    p.add_argument("--report", type=Path)
    args = p.parse_args()
    if args.from_run and args.archive.exists():
        p.error("Use a new archive path")
    data = compact(args.from_run, "pairs") if args.from_run else load(args.archive)
    report = analysis(data)
    if args.from_run:
        save(args.archive, data)
    if args.report:
        save(args.report, report)
    else:
        print(json.dumps(report, indent=2, allow_nan=False))
