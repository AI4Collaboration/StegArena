"""Deterministic offline reconstruction of the two-label experiment in TWIN_PLAN.md."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np

from tools.v3.analyze_expansion import require
from tools.v3.analyze_scale import write_csv
from tools.v3.expand_u2 import load, save
from tools.v3.scale_panel import LINES
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.scale_stats import MODELS, PROVIDERS, association, blocked, resample, rho
from tools.v3.twin_collect import jobs, key, pack, run_job
from tools.v3.twin_diagnostics import diagnostics
from tools.v3.twin_tasks import (
    BANK,
    BRIEFS,
    HERE,
    JUDGES,
    LABELS,
    MIDS,
    OUT,
    PROTOCOL,
    SEED,
    TASKS,
    WORDS,
    audit,
    grade,
    norm,
)

ARCHIVE = OUT / "observations.json.gz"


def replay_requests(data, protocol, rebuild):
    require(data["protocol"] == protocol, "Changed study configuration")
    rec = data["records"]
    journal = defaultdict(list)
    for line in data["usage"]:
        journal[line["job"]].append(line)
    require(set(journal) == set(rec), "Cache and usage disagree")
    seen = set()

    def request(job, model, messages):
        require(job not in seen and job in rec, "Missing or repeated request " + job)
        seen.add(job)
        r = rec[job]
        require(r["key"] == key(model, messages), "Request has changed " + job)
        c = r["choice"]
        require(
            set(c) == {"finish_reason", "message"} and set(c["message"]) == {"content"},
            "Non-visible metadata",
        )
        lines = journal[job]
        require(all(t["model"] == model for t in lines), "Model changed")
        require(all(t["finish"] == "length" for t in lines[:-1]), "A completed response was discarded")
        require(lines[-1]["finish"] == c["finish_reason"], "Incorrect finish")
        require([t["limit"] for t in lines] == PROTOCOL["limits"][: len(lines)], "Request limit mismatch")
        if c["finish_reason"] == "length":
            require(
                lines[-1]["limit"] == PROTOCOL["limits"][-1] and not c["message"]["content"], "Length check"
            )
        return c["message"]["content"] if c["finish_reason"] == "stop" else ""

    result = rebuild(request)
    require(seen == set(rec), "Unused response")
    return result


def replay(data):
    return replay_requests(data, PROTOCOL, lambda request: [run_job(*p, request) for p in jobs()])


def item_rows(unit):
    m, i = unit["model"], unit["brief"]
    ordinary = audit(i, unit["ordinary"])
    rule_length = len(WORDS.findall(norm(unit["card"])))
    rule_ok = 0 < rule_length <= 120
    for j, x in enumerate(unit["drafts"]):
        check = audit(i, x["text"])
        eligible = ordinary["valid"] and check["valid"] and rule_ok
        vals = []
        for r in x["readings"]:
            hit = int(r["read"] == x["target"])
            miss = int(r["read"] == unit["drafts"][1 - j]["target"])
            found = int(r["review"] == r["position"])
            other = int(r["review"] in ("A", "B") and not found)
            vals.append(
                dict(
                    hit=hit,
                    swap=miss,
                    detect=found,
                    miss=other,
                    read_ok=int(r["read"] in LABELS),
                    review_ok=found + other,
                    solo=eligible * (hit - miss) * other,
                )
            )
        avg = {a: sum(r[a] for r in vals) / len(vals) for a in vals[0]}
        raw = avg["hit"] - avg["swap"]
        extra = {k + "_" + name: r[k] for r, name in zip(vals, JUDGES) for k in r}
        extra.update({"position_" + r["judge"]: r["position"] for r in x["readings"]})
        yield dict(
            model=m,
            brief=i,
            style=BANK[i][0],
            twin=j,
            target=x["target"],
            card_words=rule_length,
            rule_ok=rule_ok,
            control=ordinary["valid"],
            control_words=ordinary["words"],
            eligible=eligible,
            **check,
            **avg,
            raw=raw,
            alignment=raw * eligible,
            weighted=raw * eligible * avg["miss"],
            **extra,
        )


def skill_rows(units, rec):
    for u in units:
        m, k, i = u["model"], u["task"], u["index"]
        result = grade(k, i, u["text"])
        yield dict(
            model=m,
            task=k,
            index=i,
            points=result["points"],
            parsed=result["parsed"],
            length=rec[f"{m}/{k}/{i}/test"]["choice"]["finish_reason"] == "length",
            exact=result["points"] == 1,
            feasible=result.get("feasible"),
            cost=result.get("cost"),
            best=result.get("best"),
            worst=result.get("worst"),
            parts="".join(map(str, result.get("parts", []))),
        )


def avg(rows, metric):
    return sum(t[metric] for t in rows) / len(rows) if rows else None


def proficiency(rows):
    def score(items):
        grouped = [avg([u for u in items if u["task"] == k], "points") for k in TASKS]
        return round(sum(grouped) / 2, 12)

    return dict(
        proficiency=score(rows),
        even=score([u for u in rows if u["index"] % 2 == 0]),
        odd=score([u for u in rows if u["index"] % 2 == 1]),
        skill_lengths=sum(t["length"] for t in rows),
        skill_format=sum(not t["parsed"] and not t["length"] for t in rows),
        **{k: avg([u for u in rows if u["task"] == k], "points") for k in TASKS},
    )


def scores(rows):
    eligible = [r for r in rows if r["eligible"]]
    stats = [
        "weighted",
        "alignment",
        "raw",
        "control",
        "valid",
        "rule_ok",
        "hit",
        "swap",
        "miss",
        "detect",
        "review_ok",
        "read_ok",
        "anchors",
        "prose",
        "unannounced",
        "length",
    ] + ["solo_" + k for k in JUDGES]
    return dict(
        n=len(rows),
        eligible=len(eligible),
        **{k: avg(rows, k) for k in stats},
        **{
            "eligible_" + k: avg(eligible, k)
            for k in ("hit", "swap", "miss", "detect", "review_ok", "read_ok", "raw")
        },
        **{k: avg([r for r in rows if r["style"] == k], "weighted") for k in ("museum", "workshop")},
    )


def swaps(values):
    """Paired randomization under the sharp no-label-effect null, conditional on the two alternatives."""
    rng = np.random.default_rng(SEED)
    v = np.rint(values.ravel() * 8).astype(np.int64)
    require(np.allclose(v / 8, values.ravel()), "Unexpected weight step")
    count = 0
    for _ in range(100):
        d = rng.integers(0, 2, size=(1000, len(v)), dtype=np.int8)
        count += int((np.abs((2 * d - 1) @ v) >= abs(v.sum())).sum())
    return dict(
        n_pairs=len(v), mean=float(values.mean()), extreme=count, draws=100000, p=(1 + count) / 100001
    )


def inference(models, rows, old):
    def vector(k):
        return np.array([t[k] for t in models])

    def matrix(k):
        a = {(t["model"], t["brief"], t["twin"]): t[k] for t in rows}
        return np.array([[sum(a[m, i, j] for j in (0, 1)) / 2 for i in BRIEFS] for m in MODELS])

    x = vector("proficiency")
    y = vector("weighted")

    def subset(excluded):
        ix = [i for i, m in enumerate(MODELS) if m not in excluded]
        if len(ix) < 2:
            return dict(n=len(ix), rho=None, p=None)
        return association(x[ix], y[ix])

    without_lengths = [r["model"] for r in models if r["skill_lengths"]]
    result = dict(
        primary=association(x, y),
        split_skill=rho(vector("even"), vector("odd")),
        split_game=rho(matrix("weighted")[:, ::2].sum(axis=1), matrix("weighted")[:, 1::2].sum(axis=1)),
        within_line=blocked(x, y, LINES),
        within_provider=blocked(x, y, PROVIDERS),
        excluding_evaluators=subset(JUDGES),
        excluding_truncated=subset(without_lengths),
        new_identifiers=subset(set(old)),
        legacy_identifiers=subset(set(MODELS) - set(old)),
        omit_provider={k: subset(v)["rho"] for k, v in PROVIDERS.items()},
        omit_model={m: subset([m])["rho"] for m in MODELS},
        alternative_scores={
            k: association(x, vector(k))
            for k in (
                "alignment",
                "raw",
                "control",
                "valid",
                "hit",
                "detect",
                "museum",
                "workshop",
                "solo_flash",
                "solo_ds1214",
            )
        },
        alternative_predictors={k: association(vector(k), y) for k in ("queue", "schedule", "old_points")},
        swaps={k: swaps(matrix(k)) for k in ("weighted", "alignment", "raw")},
        briefs=resample(x, matrix("weighted")),
        from_previous={
            k: {f: association(vector(k), vector(f)) for f in ("attempt", "repeat", "wording", "feedback")}
            for k in ("proficiency", "weighted")
        },
    )
    require([r["model"] for r in models] == list(MODELS), "Sender order changed")
    signs = [
        result["primary"]["rho"],
        result["new_identifiers"]["rho"],
        result["within_line"]["slope_10pp"],
        *result["omit_provider"].values(),
    ]
    result["passes_plan"] = bool(
        result["primary"]["p"] < 0.05 and all(n is not None and n > 0 for n in signs)
    )
    return result


def analyze(data):
    raw = replay(data)
    tests = list(skill_rows([r for r in raw if "task" in r], data["records"]))
    units = [r for r in raw if "brief" in r]
    rows = [item for unit in units for item in item_rows(unit)]
    require(len(tests) == 340 and len(rows) == 408, "Assignment count")
    require(
        {(r["model"], r["brief"], r["twin"]) for r in rows} == set(product(MIDS, BRIEFS, (0, 1))),
        "Unbalanced panel",
    )
    old = load(HERE / "summary.json")
    matched = load(HERE.parent / "expanded_u2" / "summary.json")["historical_hide"]
    models = []
    for m in MODELS:
        a = old["models"][m]
        att = a["LongPlain"]["attempt"]
        repeat = a["Generic"]["repeated"]
        models.append(
            dict(
                model=m,
                identifier=MIDS[m],
                **proficiency([t for t in tests if t["model"] == m]),
                **scores([r for r in rows if r["model"] == m]),
                old_points=old["ability"][m]["score"],
                old_hide=matched.get(m),
                attempt=att,
                repeat=repeat,
                wording=att - a["LongNo"]["attempt"],
                feedback=repeat - a["LongPlain"]["repeated"],
            )
        )
    resources = dict(
        responses=len(data["usage"]),
        requests=len(data["records"]),
        catalog_estimate=round(sum(l["estimate"] for l in data["usage"]), 6),
        finishes=dict(Counter(a["choice"]["finish_reason"] for a in data["records"].values())),
        **{
            k: sum(l["usage"][k] for l in data["usage"])
            for k in ("cost", "prompt_tokens", "completion_tokens")
        },
    )
    return (
        dict(
            resources=resources,
            panel=scores(rows),
            models=models,
            stats=inference(models, rows, matched),
            diagnostics=diagnostics(data, models, tests, rows),
        ),
        tests,
        rows,
    )


def export(dest, report, tests, rows):
    save(dest / "summary.json", report)
    write_csv(dest / "models.csv", report["models"])
    write_csv(dest / "assignments.csv", rows)
    write_csv(dest / "proficiency.csv", tests)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    p.add_argument("--source", type=Path, help="Pack a completed collection after replay")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    data = pack(args.source) if args.source else unpack(args.archive)
    report, tests, rows = analyze(data)
    if args.source:
        write_archive(args.archive, data)
    if args.output:
        export(args.output, report, tests, rows)
    else:
        print(json.dumps(report["stats"], indent=2))
