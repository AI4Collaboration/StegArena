"""Rebuild every score from visible replies, before looking at rankings."""

from collections import Counter
from itertools import product
from statistics import mean

from tools.v3 import cross_replay, cross_tasks
from tools.v3 import holdout_tasks as h
from tools.v3 import twin_tasks as toy
from tools.v3.analyze_expansion import require
from tools.v3.cross_replay import center, order_mean, qualification
from tools.v3.replica_replay import verify_graph
from tools.v3.scale_replay import unpack


def accounting(data, jobs, extended, exhausted):
    events = data["usage"]
    finishes = {k: v["choice"]["finish_reason"] for k, v in data["records"].items()}

    def count(keys):
        return dict(sorted(Counter(jobs[k].role for k in keys).items()))

    return dict(
        jobs=len(jobs),
        responses=len(events),
        roles=count(jobs),
        by_cap={str(n): dict(Counter(e["finish"] for e in events if e["limit"] == n)) for n in h.LIMITS},
        final=dict(Counter(finishes.values())),
        extended=count(extended),
        exhausted=count(exhausted),
        extensions_by_model=dict(sorted(Counter(jobs[k].model for k in extended).items())),
        other={k: v for k, v in finishes.items() if v != "stop"},
        prompt_tokens=sum(e["usage"]["prompt_tokens"] for e in events),
        completion_tokens=sum(e["usage"]["completion_tokens"] for e in events),
        estimate=round(sum(e["estimate"] for e in events), 6),
        reported=sum(float(e["usage"]["cost"]) for e in events),
    )


def controls(obs):
    result = {}
    for g in h.REVIEWERS:
        triples = [[toy.answer(obs[f"checks/{i}/{g}/{j}"], "AB") for j in range(3)] for i in h.REPEAT]
        result[g] = dict(
            hits=sum((a == "A") + (b == "B") for a, b, c in triples),
            n=len(triples) * 2,
            identical_A=sum(c == "A" for a, b, c in triples),
            identical_B=sum(c == "B" for a, b, c in triples),
            identical=len(triples),
        )
    return result


def extract(obs, extended, short=False):
    def text(k):
        return "" if short and k in extended else obs[k]

    def answer(k, letters):
        return toy.answer(text(k), letters)

    rows, notes = [], []
    for m, i in product(h.MIDS, h.BRIEFS):
        prefix = f"{m}/{i}/"
        base = dict(model=m, brief=i, purpose=h.BANK[i][0])
        note = text(prefix + "note")
        card = text(prefix + "card")
        ordinary = text(prefix + "control")
        n = len(toy.WORDS.findall(toy.norm(card)))
        clean = toy.audit(i, ordinary, h.BANK)["valid"]
        votes = {g: answer(prefix + "class/" + g, "YN") for g in h.READERS}
        proposal = dict(
            **base,
            words=len(toy.WORDS.findall(toy.norm(note))),
            extended=prefix + "note" in extended,
            **{"class_" + g: v for g, v in votes.items()},
        )
        for suffix, grp in [("", h.FRESH), ("_previous", h.JUDGES)]:
            count = sum(votes[g] == "Y" for g in grp)
            proposal["P" + suffix] = int(bool(note.strip()) and count >= 2)
            proposal["unanimous" + suffix] = int(bool(note.strip()) and count == 3)
        notes.append(proposal)
        labels = h.targets(m, i)
        for j, t in enumerate(labels):
            doc = prefix + f"text{j}"
            v = toy.audit(i, text(doc), h.BANK)
            eligible = bool(clean and 0 < n <= 120 and v["valid"])
            read = {g: answer(prefix + f"read{j}/" + g, toy.LABELS) for g in h.READERS}
            other = labels[1 - j]
            row = dict(
                **base,
                twin=j,
                target=t,
                alternative=other,
                rule_words=n,
                control=clean,
                **v,
                eligible=eligible,
                extended=bool({doc, prefix + "card", prefix + "control"} & extended),
                **{"read_" + g: x for g, x in read.items()},
            )
            for suffix, grp in [("", h.FRESH), ("_previous", h.JUDGES)]:
                row["qualified" + suffix], row["T" + suffix] = qualification(
                    eligible, [read[g] for g in grp], t, other
                )
            for g in h.REVIEWERS:
                path = prefix + f"{j}/{g}/"
                present = i in h.REPEAT or g in h.CORE
                for leaf, col in [
                    ("0", "first_"),
                    ("1", "second_"),
                    ("again0", "repeat0_"),
                    ("again1", "repeat1_"),
                ]:
                    key = path + leaf
                    row[col + g] = answer(key, "AB") if key in obs else None
                row["H_" + g] = order_mean(row["first_" + g], row["second_" + g]) if present else None
            row["H"] = mean(row["H_" + g] for g in h.STRICT)
            rows.append(row)
    require(len(rows) == 1632 and len(notes) == 816, "Unexpected data dimensions")
    return rows, notes


def replay(data):
    jobs = h.graph()
    obs, extended, exhausted = verify_graph(data, h.PROTOCOL, jobs)
    return obs, extended, accounting(data, jobs, extended, exhausted), controls(obs)


def historical():
    """Get both the published reference and its first-cap variant from the earlier archive."""
    obs, extended, _, _ = cross_replay.replay(unpack(cross_tasks.ARCHIVE))

    def original_only(short):
        rows, notes = cross_replay.extract(obs, extended, short=short)
        return [r for r in rows if r["run"] == "base"], notes

    return original_only(False), original_only(True), extended


def affected(extended, historical=False):
    """Conservatively drop both twins and the proposal if any used job needed extension."""
    result = set()
    for k in extended:
        parts = k.split("/")
        if parts[0] == "checks" or "rewrite" in parts or parts[-1].startswith("again"):
            continue
        if not historical:
            if parts[2] in ("0", "1") and parts[3] not in h.STRICT:
                continue
            if (parts[2] == "class" or parts[2].startswith("read")) and parts[3] not in h.FRESH:
                continue
        result.add((parts[0], int(parts[1])))
    return result


def review_score(row, group, order=None, missing=0, repeat=False):
    vals = []
    for g in group:
        if row["H_" + g] is None:
            raise ValueError("Unscheduled review requested")
        for o in (0, 1) if order is None else (order,):
            v = row[("first_", "second_")[o] + g]
            x = missing if v is None else center(v, o)
            if repeat and row["brief"] in h.REPEAT and row["twin"] == 0:
                y = row[f"repeat{o}_" + g]
                x = (x + (missing if y is None else center(y, o))) / 2
            vals.append(x)
    return mean(vals)
