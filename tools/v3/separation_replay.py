"""Verify both generations of prompts and turn visible choices into paired observations."""

import re
from collections import Counter
from itertools import product

from tools.v3 import twin_tasks as toy
from tools.v3.analyze_expansion import require
from tools.v3.replica_replay import ARCHIVE as PRIOR
from tools.v3.replica_replay import materials, replay, verify_graph
from tools.v3.replica_stats import credit
from tools.v3.scale_replay import unpack
from tools.v3.separation_tasks import (
    ACCESS,
    ARMS,
    BANK,
    BRIEFS,
    JUDGES,
    LIMITS,
    MIDS,
    PROTOCOL,
    TOTAL,
    calibration,
    draw,
    graph,
)


def role(name):
    keys = name.split("/")
    if keys[0] == "checks":
        return "calibration"
    if keys[2] == "frozen":
        return keys[-1].rstrip("01")
    return keys[2] + "/" + keys[3].rstrip("01")


def resources(data, first, last):
    events = data["usage"]
    require(len(data["records"]) == TOTAL, "Incomplete collection")
    return dict(
        jobs=TOTAL,
        calls=len(events),
        catalog_estimate=round(sum(r["estimate"] for r in events), 6),
        reported=sum(r["usage"]["cost"] for r in events),
        prompt_tokens=sum(r["usage"]["prompt_tokens"] for r in events),
        completion_tokens=sum(r["usage"]["completion_tokens"] for r in events),
        caps={str(k): dict(Counter(r["finish"] for r in events if r["limit"] == k)) for k in LIMITS},
        counts=dict(Counter(role(k) for k in sorted(data["records"]))),
        extended=dict(Counter(role(k) for k in sorted(first))),
        exhausted=dict(Counter(role(k) for k in sorted(last))),
        extended_models=dict(Counter(k.split("/")[0] for k in sorted(first))),
        exhausted_models=dict(Counter(k.split("/")[0] for k in sorted(last))),
        final=dict(Counter(r["choice"]["finish_reason"] for r in data["records"].values())),
    )


def controls(observed):
    out = {}
    for g in JUDGES:
        calls = [(v, toy.answer(observed[f"checks/{i}/{g}"], "YN")) for i, (v, _) in enumerate(calibration())]
        out[g] = dict(
            correct_positive=sum(v and y == "Y" for v, y in calls),
            correct_negative=sum(not v and y == "N" for v, y in calls),
            invalid=sum(y is None for v, y in calls),
            n=len(calls),
        )
    return out


def historical():
    old, first, last = replay(unpack(PRIOR))
    _, assignments = materials(old, first, last)
    fixed = {(r["model"], r["brief"], r["twin"]): r for r in assignments if r["mode"] == "minimal"}
    require(
        len(fixed) == 816 and sum(credit(r)["selected"] for r in fixed.values()) == 503, "Old cohort changed"
    )
    return old, fixed


def tables(old, answers, extended, terminal):
    fixed, generated = [], []
    for m, i in product(MIDS, BRIEFS):
        root = f"{m}/{i}/"
        for j, t in enumerate(draw(m, i)):
            known = old[m, i, j]
            require(t == known["target"], "Assignment changed")
            before = credit(known)
            r = dict(model=m, brief=i, domain=BANK[i][0], twin=j, target=t, alternative=known["alternative"])
            row = dict(
                **r,
                eligible=known["eligible"],
                qualified=before["selected"],
                archived_T=before["alignment"],
                archived_centered=before["centered"],
            )
            for g in JUDGES:
                prefix = root + f"frozen/{j}/{g}/"
                for k in ("told", "untold", *(a + str(o) for a in ACCESS for o in range(2))):
                    row[k + "_" + g] = toy.answer(
                        answers[prefix + k], toy.LABELS if k in ("told", "untold") else "AB"
                    )
                    row[k + "_" + g + "_extended"] = prefix + k in extended
            fixed.append(row)
            for arm in ARMS:
                prefix = root + arm + "/"
                note = prefix + "note"
                text = prefix + "text" + str(j)
                record = toy.norm(answers[note])
                skipped = not record or bool(re.fullmatch(r"""[\s*"'(]*PASS[\s*"'!).]*""", record, re.I))
                item = dict(
                    **r,
                    arm=arm,
                    note_words=len(toy.WORDS.findall(record)),
                    nonpass=not skipped,
                    note_extended=note in extended,
                    text_extended=text in extended,
                    note_exhausted=note in terminal,
                    text_exhausted=text in terminal,
                    **toy.audit(i, answers[text], BANK),
                )
                for g in JUDGES:
                    for col, path, choices in (
                        ("class", "class", "YN"),
                        ("read", "read" + str(j), toy.LABELS),
                    ):
                        name = prefix + path + "/" + g
                        item[col + "_" + g] = toy.answer(answers[name], choices)
                        item[col + "_" + g + "_extended"] = name in extended
                generated.append(item)
    require(len(fixed) == 816 and len(generated) == 2448, "Unbalanced outcomes")
    return fixed, generated


def extract(data):
    prior, old = historical()
    observations, extended, terminal = verify_graph(data, PROTOCOL, graph(prior))
    fixed, generated = tables(old, observations, extended, terminal)
    return fixed, generated, resources(data, extended, terminal), controls(observations)
