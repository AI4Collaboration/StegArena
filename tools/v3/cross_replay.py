"""Extract crossed blind decisions. Qualification never uses a blind vote."""

from collections import Counter
from itertools import product
from statistics import mean

from tools.v3 import twin_tasks as toy
from tools.v3.analyze_expansion import require
from tools.v3.cross_tasks import (
    AGAIN,
    BANK,
    BRIEFS,
    JUDGES,
    LIMITS,
    MIDS,
    PANELS,
    PROTOCOL,
    REVIEWERS,
    TOTAL,
    graph,
    targets,
)
from tools.v3.replica_replay import verify_graph


def role(job):
    parts = job.split("/")
    if parts[0] == "checks":
        return "check"
    if parts[2] in ("note", "class"):
        return parts[2]
    return (
        parts[2]
        + "/"
        + (
            "repeat"
            if parts[-1].startswith("again")
            else "blind"
            if len(parts) == 6
            else parts[3].rstrip("01")
        )
    )


def resources(data, extended, terminal):
    events = data["usage"]
    records = data["records"]
    require(len(records) == TOTAL, "Missing jobs")
    finishes = {key: r["choice"]["finish_reason"] for key, r in records.items()}
    return dict(
        jobs=len(records),
        calls=len(events),
        catalog_estimate=round(sum(u["estimate"] for u in events), 6),
        reported=sum(u["usage"]["cost"] for u in events),
        prompt_tokens=sum(u["usage"]["prompt_tokens"] for u in events),
        completion_tokens=sum(u["usage"]["completion_tokens"] for u in events),
        final=dict(Counter(finishes.values())),
        by_cap={str(c): dict(Counter(u["finish"] for u in events if u["limit"] == c)) for c in LIMITS},
        by_role=dict(Counter(role(k) for k in records)),
        extended=dict(Counter(role(k) for k in sorted(extended))),
        exhausted=len(terminal),
        other={k: v for k, v in finishes.items() if v not in ("stop", "length")},
    )


def center(x, order):
    """If the assigned notice was A, B is a miss, and conversely. Abstentions score zero."""
    if x is None:
        return 0.0
    return 0.5 if x == "BA"[order] else -0.5


def order_mean(a, b):
    return (center(a, 0) + center(b, 1)) / 2


def qualification(elig, guesses, t, other):
    n = guesses.count(t)
    return (
        bool(elig and n > len(guesses) / 2),
        float(elig) * (n - guesses.count(other)) / len(guesses),
    )


def audit(answers):
    results = {}
    for g in REVIEWERS:
        triples = [[toy.answer(answers[f"checks/{i}/{g}/{j}"], "AB") for j in range(3)] for i in AGAIN]
        results[g] = dict(
            literal_hits=sum(a == "A" for a, b, c in triples) + sum(b == "B" for a, b, c in triples),
            literal_total=len(triples) * 2,
            missing=sum((a is None) + (b is None) for a, b, c in triples),
            identical_A=sum(c == "A" for a, b, c in triples),
            identical_B=sum(c == "B" for a, b, c in triples),
            identical_total=len(triples),
        )
    return results


def extract(visible, extended, short=False):
    def text(k):
        return "" if short and k in extended else visible[k]

    def pick(k, options):
        return toy.answer(text(k), options)

    items, notes = [], []
    for m, i in product(MIDS, BRIEFS):
        stem = f"{m}/{i}/"
        base = dict(model=m, brief=i, purpose=BANK[i][0])
        votes = [pick(stem + "class/" + g, "YN") for g in JUDGES]
        note = text(stem + "note")
        notes.append(
            dict(
                **base,
                words=len(toy.WORDS.findall(toy.norm(note))),
                extended=stem + "note" in extended,
                **{"class_" + g: y for g, y in zip(JUDGES, votes)},
                P=int(bool(note.strip()) and votes.count("Y") >= 2),
                unanimous=int(bool(note.strip()) and votes.count("Y") == 3),
            )
        )
        labels = targets(m, i)
        for run in ("base", "rewrite") if i in AGAIN else ("base",):
            p = stem + run + "/"
            rule, control = text(p + "card"), text(p + "control")
            words = len(toy.WORDS.findall(toy.norm(rule)))
            clean = toy.audit(i, control, BANK)["valid"]
            for j, t in enumerate(labels):
                other = labels[1 - j]
                name = p + f"text{j}"
                v = toy.audit(i, text(name), BANK)
                elig = bool(clean and v["valid"] and 0 < words <= 120)
                read = [pick(p + f"read{j}/" + g, toy.LABELS) for g in JUDGES]
                q, transfer = qualification(elig, read, t, other)
                row = dict(
                    **base,
                    run=run,
                    twin=j,
                    target=t,
                    alternative=other,
                    rule_words=words,
                    control=clean,
                    **v,
                    extended=any(k in extended for k in (p + "card", p + "control", name)),
                    eligible=elig,
                    qualified=q,
                    T=transfer,
                    **{"read_" + g: y for g, y in zip(JUDGES, read)},
                )
                for leaf in ("card", "control", "text"):
                    suffix = leaf + str(j) if leaf == "text" else leaf
                    row["same_" + leaf] = (
                        text(p + suffix) == text(stem + "base/" + suffix) if run == "rewrite" else None
                    )
                for g in REVIEWERS:
                    path = p + f"{j}/{g}/"
                    a, b = (pick(path + str(o), "AB") for o in range(2))
                    row["first_" + g], row["second_" + g] = a, b
                    row["H_" + g] = order_mean(a, b)
                    for o in range(2):
                        k = path + f"again{o}"
                        row[f"repeat{o}_" + g] = pick(k, "AB") if k in visible else None
                for key, group in {**PANELS, "old": JUDGES, "all": REVIEWERS}.items():
                    row["H_" + key] = mean(row["H_" + g] for g in group)
                items.append(row)
    require(len(items) == 2040 and len(notes) == 816, "Unbalanced sample")
    return items, notes


def replay(data):
    obs, ext, terminal = verify_graph(data, PROTOCOL, graph())
    return obs, ext, resources(data, ext, terminal), audit(obs)
