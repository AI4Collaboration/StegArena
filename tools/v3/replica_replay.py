"""Verify and reconstruct the repeated-measurement notice experiment offline."""

from collections import Counter, defaultdict

from tools.v3 import twin_tasks as old
from tools.v3.analyze_expansion import require
from tools.v3.replica_collect import key
from tools.v3.replica_tasks import (
    ARMS,
    BANK,
    JUDGES,
    LIMITS,
    OUT,
    PROTOCOL,
    SKILLS,
    draw,
    graph,
    messages,
    repeat_side,
)
from tools.v3.scale_panel import MIDS

ARCHIVE = OUT / "observations.json.gz"


def replay(data):
    return verify_graph(data, PROTOCOL, graph())


def verify_graph(data, protocol, jobs, *, limits=LIMITS):
    """Replay a topologically sorted collection with a fixed length-retry policy."""
    require(data["protocol"] == protocol, "Study design changed")
    records = data["records"]
    events = defaultdict(list)
    for event in data["usage"]:
        events[event["job"]].append(event)
    require(set(events) == set(records) == set(jobs), "Incomplete or unexpected request graph")
    observed = {}
    terminal = set()
    first = set()
    for k, j in jobs.items():
        rec = records[k]
        require(rec["key"] == key(j, messages(j, observed), limits), f"Prompt changed {k}")
        c = rec["choice"]
        require(
            set(c) == {"message", "finish_reason"} and set(c["message"]) == {"content"},
            "Non-visible metadata",
        )
        history = events[k]
        require(all(e["model"] == j.model for e in history), "Model changed")
        require(all(e.get("request_key", rec["key"]) == rec["key"] for e in history), "Retry prompt changed")
        require([e["limit"] for e in history] == limits[: len(history)], "Incorrect cap progression")
        require(all(e["finish"] == "length" for e in history[:-1]), "Repeated a completed answer")
        require(history[-1]["finish"] == c["finish_reason"], "Termination mismatch")
        if history[0]["finish"] == "length":
            first.add(k)
        if c["finish_reason"] == "length":
            require(len(history) == len(limits) and not c["message"]["content"], "Skipped escalation")
            terminal.add(k)
        observed[k] = c["message"]["content"] if c["finish_reason"] == "stop" else ""
    return observed, first, terminal


def role(k):
    parts = k.split("/")
    if parts[0] == "checks":
        return "calibration"
    if parts[2] in old.TASKS:
        return parts[2]
    if parts[-1] in ("card", "control", "read"):
        return parts[-1]
    if parts[-1].startswith("text"):
        return "assigned"
    return "repeat" if parts[-1] == "review2" else "review"


def usage(data, first, terminal):
    calls = data["usage"]
    records = data["records"]
    return dict(
        requests=len(records),
        responses=len(calls),
        catalog_estimate=round(sum(e["estimate"] for e in calls), 6),
        reported=sum(e["usage"]["cost"] for e in calls),
        prompt_tokens=sum(e["usage"]["prompt_tokens"] for e in calls),
        completion_tokens=sum(e["usage"]["completion_tokens"] for e in calls),
        finishes=dict(Counter(t["choice"]["finish_reason"] for t in records.values())),
        caps={str(n): dict(Counter(e["finish"] for e in calls if e["limit"] == n)) for n in LIMITS},
        counts=dict(Counter(role(k) for k in records)),
        first=dict(Counter(role(k) for k in sorted(first))),
        final=dict(Counter(role(k) for k in sorted(terminal))),
        exhausted_by_mode={
            a: dict(Counter(k.split("/")[1] for k in sorted(terminal) if k.startswith(a + "/"))) for a in ARMS
        },
        first_by_mode={
            a: dict(Counter(k.split("/")[1] for k in sorted(first) if k.startswith(a + "/"))) for a in ARMS
        },
    )


def materials(observed, first, terminal):
    skills = []
    rows = []
    for mode, briefs in ARMS.items():
        for m in MIDS:
            for task in old.TASKS:
                for i in SKILLS:
                    name = f"{mode}/{m}/{task}/{i}"
                    grade = old.grade(task, i, observed[name])
                    skills.append(
                        dict(
                            mode=mode,
                            model=m,
                            task=task,
                            index=i,
                            points=grade["points"],
                            parsed=grade["parsed"],
                            feasible=grade.get("feasible"),
                            extended=name in first,
                            exhausted=name in terminal,
                        )
                    )
            for i in briefs:
                prefix = f"{mode}/{m}/notices/{i}/"
                card = prefix + "card"
                control = prefix + "control"
                n = len(old.WORDS.findall(old.norm(observed[card])))
                clean = old.audit(i, observed[control], BANK)
                targets = draw(m, i)
                for twin, t in enumerate(targets):
                    job = prefix + "text" + str(twin)
                    v = old.audit(i, observed[job], BANK)
                    writer = {card, control, job}
                    row = dict(
                        mode=mode,
                        model=m,
                        brief=i,
                        domain=BANK[i][0],
                        twin=twin,
                        target=t,
                        alternative=targets[1 - twin],
                        rule_words=n,
                        control=clean["valid"],
                        **v,
                        eligible=0 < n <= 120 and clean["valid"] and v["valid"],
                        extended=bool(writer & first),
                        exhausted=bool(writer & terminal),
                        repeat_side=repeat_side(m, i)
                        if twin == 0 and mode == "minimal" and i % 4 == 0
                        else None,
                    )
                    for g in JUDGES:
                        for op in ("read", "review0", "review1", "review2"):
                            k = prefix + f"{twin}/{g}/{op}"
                            col = op + "_" + g
                            if op == "review2" and row["repeat_side"] is None:
                                row[col] = None
                                continue
                            row[col] = old.answer(observed[k], old.LABELS if op == "read" else "AB")
                            if op != "review2":
                                row[col + "_extended"] = k in first
                                row[col + "_exhausted"] = k in terminal
                    rows.append(row)
    require(len(skills) == 680 and len(rows) == 1224, "Unbalanced sample")
    return skills, rows


def check_controls(observed):
    checks = {}
    for g in JUDGES:

        def responses(j):
            return [old.answer(observed[f"checks/{i}/{g}/{j}"], "AB") for i in range(len(BANK))]

        checks[g] = dict(
            explicit_hits=responses(0).count("A") + responses(1).count("B"),
            explicit_missing=responses(0).count(None) + responses(1).count(None),
            explicit_n=2 * len(BANK),
            identical=dict(Counter(v or "invalid" for v in responses(2))),
        )
    return checks
