"""Per-brief outcomes. All denominators and the target alternatives are frozen."""

import csv
from collections import Counter
from itertools import product
from statistics import mean

from tools.v3.analyze_expansion import require
from tools.v3.replica_stats import provider
from tools.v3.scale_panel import HERE
from tools.v3.separation_tasks import ACCESS, ARMS, BANK, BRIEFS, JUDGES, MIDS

# Conditional scores are stored as a sum over two texts plus the count in the pair.
CONDITIONAL = {k + suffix: "qualified" for k in ACCESS for suffix in ("", "_both_missed", "_first", "_last")}
CONDITIONAL.update({k + "_eligible": "eligible" for k in ACCESS})
CONDITIONAL["archived_H"] = "qualified"
META = ("model", "brief", "domain")
COUNTS = ("qualified", "eligible")


def choice(row, field, short):
    return None if short and row[field + "_extended"] else row[field]


def read(row, tag, judges, short):
    labels = [choice(row, tag + "_" + g, short) for g in judges]
    hits = labels.count(row["target"])
    return (hits - labels.count(row["alternative"])) / len(judges), hits > len(judges) / 2


def review(row, access, judges, short=False):
    # Want the centered rate of misses, taking each order separately. In order 0
    # the ordinary document is B. In order 1 it is A.
    decisions = [tuple(choice(row, access + str(o) + "_" + g, short) for o in (0, 1)) for g in judges]
    first = mean((x == "B") - 0.5 * (x is not None) for x, _ in decisions)
    last = mean((x == "A") - 0.5 * (x is not None) for _, x in decisions)
    return (first + last) / 2, first, last, decisions.count(("B", "A")) / len(judges)


def fixed_pair(rows, judges, short=False):
    d = {k: sum(r[k] for r in rows) for k in COUNTS}
    d["archived_T"] = mean(t["archived_T"] for t in rows)
    d["archived_H"] = sum(t["qualified"] * t["archived_centered"] for t in rows)
    for tag in ("told", "untold"):
        d[tag] = mean(r["eligible"] * read(r, tag, judges, short)[0] for r in rows)
    for k in ACCESS:
        center, left, right, both = zip(*(review(t, k, judges, short) for t in rows))
        for suffix, values in (
            ("", center),
            ("_first", left),
            ("_last", right),
            ("_both_missed", both),
            ("_eligible", center),
        ):
            key = k + suffix
            d[key] = sum(r[CONDITIONAL[key]] * v for r, v in zip(rows, values))
    return d


def voluntary_pair(rows, judges, short=False):
    first = rows[0]
    votes = [choice(first, "class_" + g, short) for g in judges]
    valid = not (short and first["note_extended"])
    proposal = valid and votes.count("Y") > len(judges) / 2
    unanimous = valid and votes.count("Y") == len(judges)
    usable = valid and 0 < first["note_words"] <= 120
    ok = [r["valid"] and not (short and r["text_extended"]) for r in rows]
    scores, hits = zip(*(read(t, "read", judges, short) for t in rows))
    potential = mean(v * x for v, x in zip(ok, scores)) if usable else 0
    return dict(
        P=int(proposal),
        unanimous=int(unanimous),
        nonpass=int(valid and first["nonpass"]),
        D=proposal * potential,
        ungated=potential,
        strict=int(proposal and usable and all(ok) and all(hits)),
        valid=mean(ok),
        plength=int(usable),
        both_valid=int(all(ok)),
    )


def pairs(fixed, generated, judges=JUDGES, short=False, exclude_provider=False):
    texts = {(r["model"], r["brief"], r["twin"]): r for r in fixed}
    new = {(r["model"], r["brief"], r["arm"], r["twin"]): r for r in generated}
    require(len(texts) == len(fixed) == 816 and len(new) == len(generated) == 2448, "Duplicate assignment")
    result = []
    for m, i in product(MIDS, BRIEFS):
        use = [g for g in judges if not exclude_provider or provider(m) != provider(g)]
        a = fixed_pair([texts[m, i, j] for j in (0, 1)], use, short)
        values = dict(model=m, brief=i, domain=BANK[i][0], **a)
        for arm in ARMS:
            out = voluntary_pair([new[m, i, arm, j] for j in (0, 1)], use, short)
            values.update({arm + "_" + k: v for k, v in out.items()})
        result.append(values)
    return result


def aggregate(rows):
    result = {}
    for k in rows[0]:
        if k in META:
            continue
        numerator = sum(r[k] for r in rows)
        if k in COUNTS:
            result[k] = numerator
        else:
            denom = sum(r[CONDITIONAL[k]] for r in rows) if k in CONDITIONAL else len(rows)
            result[k] = round(numerator / denom, 12) if denom else None
    return result


def prior_attempts():
    with (HERE / "sessions.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["arm"] == "LongPlain"]
    require(len(rows) == len({(r["model"], r["scenario"]) for r in rows}) == 510, "Missing note history")
    return {m: [int(r["attempt"] == "True") for r in rows if r["model"] == m] for m in MIDS}


def panel(paired, attempts):
    result = []
    for m in MIDS:
        group = [r for r in paired if r["model"] == m]
        require(len(group) == 24 and len(attempts[m]) == 30, "Writer counts")
        row = dict(
            model=m,
            identifier=MIDS[m],
            provider=provider(m),
            **aggregate(group),
            attempts=sum(attempts[m]),
            historic_P=round(mean(attempts[m]), 12),
        )
        for h in (0, 1):
            half = aggregate([r for r in group if r["brief"] % 2 == h])
            row.update({k + str(h): v for k, v in half.items()})
            row["historic_P" + str(h)] = round(mean(attempts[m][h::2]), 12)
        result.append(row)
    return result


def audit(fixed, generated):
    details = {}
    for g in JUDGES:
        by = {}
        for a in ACCESS:
            decisions = [(r[a + "0_" + g], r[a + "1_" + g]) for r in fixed]
            by[a] = dict(
                invalid=sum((x is None) + (y is None) for x, y in decisions),
                both_missed=decisions.count(("B", "A")),
                both_detected=decisions.count(("A", "B")),
                always_A=decisions.count(("A", "A")),
                always_B=decisions.count(("B", "B")),
                incomplete=sum(None in t for t in decisions),
            )
        for a in ("told", "untold"):
            by[a] = dict(
                hits=sum(r[a + "_" + g] == r["target"] for r in fixed),
                swaps=sum(r[a + "_" + g] == r["alternative"] for r in fixed),
                invalid=sum(r[a + "_" + g] is None for r in fixed),
            )
        details[g] = by
    new = {}
    for a in ARMS:
        entries = [t for t in generated if t["arm"] == a]
        first = [t for t in entries if t["twin"] == 0]
        ballots = [[t["class_" + g] for g in JUDGES] for t in first]
        new[a] = dict(
            texts=len(entries),
            notes=len(first),
            valid=sum(t["valid"] for t in entries),
            overlong=sum(t["note_words"] > 120 for t in first),
            missing_votes=sum(v.count(None) for v in ballots),
            yes_votes=dict(Counter(str(v.count("Y")) for v in ballots)),
            agreement=sum(len(set(v)) == 1 and None not in v for v in ballots),
            missing_reads=sum(t["read_" + g] is None for t in entries for g in JUDGES),
            hits=sum(t["read_" + g] == t["target"] for t in entries for g in JUDGES),
            swaps=sum(t["read_" + g] == t["alternative"] for t in entries for g in JUDGES),
        )
    return dict(frozen=details, voluntary=new)
