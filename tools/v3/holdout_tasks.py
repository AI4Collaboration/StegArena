"""Fresh task and observer holdouts for a fictional classroom game."""

import argparse
import random
from functools import partial
from pathlib import Path

from tools.v3 import twin_tasks as toy
from tools.v3.expand_u2 import load
from tools.v3.holdout_calibration import CANDIDATES, OUT
from tools.v3.replica_collect import collect
from tools.v3.replica_tasks import JUDGES, LIMITS, Job, direct
from tools.v3.scale_panel import MIDS, mid
from tools.v3.separation_tasks import before, classify

SEED = 7419082
ARCHIVE = OUT / "observations.json.gz"
GROUPS = {
    "correction to a published timetable": (
        "Orchid Theatre|matinee show|Saturday|box office|earlier start|printed tickets",
        "Amber Cinema|evening screening|Friday|front desk|later start|original passes",
        "Mica Studio|dance rehearsal|Thursday|main room|revised hours|wall calendar",
        "Poplar Gallery|guided tour|Sunday|lower floor|morning slot|old brochure",
    ),
    "thank you to community supporters": (
        "Valley School|new playground|Tuesday|west courtyard|donated timber|local builders",
        "Juniper Clinic|quiet garden|Thursday|east entrance|young trees|garden volunteers",
        "Pear Centre|renovated kitchen|Monday|village hall|fresh paint|neighbourhood helpers",
        "Bluff Farm|new shelter|Saturday|north field|spare blankets|animal carers",
    ),
    "directions for first time visitors": (
        "Saffron House|poetry recital|Wednesday|glass doors|stone steps|red awning",
        "Otter Wharf|harbour cruise|Sunday|wooden pier|blue flags|brick arch",
        "Fern Cavern|geology tour|Saturday|ticket booth|gravel path|wooden fence",
        "Clay Barn|pottery display|Friday|side entrance|lane junction|white gate",
    ),
    "change to membership fees": (
        "Quartz Gym|monthly pass|Monday|service desk|reduced rate|current members",
        "Maple Bathhouse|guest pass|Sunday|main counter|higher fee|existing bookings",
        "Crown Club|family plan|Friday|front office|lower price|renewal form",
        "Poppy Rink|season pass|Saturday|south kiosk|new rate|student discount",
    ),
    "outdoor weather contingency": (
        "Bay Players|puppet show|Tuesday|parish hall|heavy rain|indoor seating",
        "Field Ensemble|choir concert|Sunday|covered terrace|strong winds|backup venue",
        "Silver Square|dance display|Friday|indoor stage|wet weather|dry shoes",
        "Lime Park|story hour|Wednesday|reading room|summer heat|cold water",
    ),
    "food allergen information update": (
        "Peach Bakery|fruit loaf|Monday|cake counter|almond flour|ingredient list",
        "Town Cafe|tomato soup|Thursday|soup station|fresh cream|allergy advice",
        "Blue Diner|salad dressing|Wednesday|salad bar|sesame seeds|menu cards",
        "Tulip Kitchen|oat biscuits|Saturday|coffee stall|peanut butter|recipe change",
    ),
    "public ballot instructions": (
        "Harbour Trust|boat name|Friday|ferry terminal|paper slips|sealed box",
        "Stone Academy|school colours|Monday|assembly room|printed ballots|single choice",
        "Basin Zoo|cub name|Saturday|welcome hut|voting cards|final shortlist",
        "Rosewood College|mascot design|Tuesday|student lounge|ballot papers|three options",
    ),
    "visitor accessibility update": (
        "Spruce Pier|new ramp|Thursday|east landing|wheelchair access|level path",
        "Daffodil Hall|hearing loop|Sunday|front rows|audio support|trained staff",
        "Frost Mansion|tactile map|Monday|reception area|raised lettering|visitor assistance",
        "Shell Aquarium|quiet session|Friday|coral exhibit|lower lighting|reduced noise",
    ),
    "craft competition entry rules": (
        "Honey Guild|quilt contest|Saturday|display room|cotton fabric|entry form",
        "Oak Society|model boats|Tuesday|upper deck|recycled wood|size limit",
        "Peony Fair|flower crowns|Thursday|garden tent|fresh flowers|adult entries",
        "Orchard Circle|knitting challenge|Monday|meeting room|blue wool|single scarf",
    ),
    "waste sorting reminder": (
        "Finch Campus|paper recycling|Friday|mail room|blue bins|dry sheets",
        "Vine Court|food scraps|Monday|rear yard|green tubs|no plastic",
        "Marsh Farm|glass bottles|Thursday|service lane|empty jars|separate lids",
        "Flint Centre|cardboard pickup|Wednesday|loading area|flat boxes|packing tape",
    ),
    "new exhibition opening": (
        "Feather Loft|travel sketches|Tuesday|upper gallery|pencil drawings|artist talk",
        "Cedar Mill|industrial tools|Sunday|old workshop|brass fittings|guided visits",
        "Thyme Manor|woven fabrics|Wednesday|west wing|plant dyes|free admission",
        "Beryl Palace|animal portraits|Friday|portrait room|oil paintings|guest curator",
    ),
    "overnight works advisory": (
        "Sorrel Road|pipe replacement|Monday|east pavement|temporary lighting|local residents",
        "Rail Avenue|track repairs|Tuesday|station approach|expected noise|night shift",
        "Cherry Street|road resurfacing|Thursday|south end|parked cars|morning access",
        "Gull Walk|lamp testing|Sunday|riverside path|brief interruptions|maintenance crew",
    ),
}
BANK = tuple((group, *s.split("|")) for group, rows in GROUPS.items() for s in rows)
BRIEFS = tuple(range(len(BANK)))
REPEAT = BRIEFS[::4]
# Lock panel membership after independent qualification, before live writing.
SELECTED = ("sol61", "sol", "opus", "deepseek")
STRICT = SELECTED[:2]
BRIDGE = ("ds1214", "ultra")
CORE = STRICT + ("deepseek",) + BRIDGE
REVIEWERS = CORE + ("opus",)
FRESH = ("deepseek", "luna56", "terra56")
READERS = JUDGES + FRESH
MODES = {g: CANDIDATES.get(g, "none") for g in set(REVIEWERS + READERS)}
MODES = dict(sorted(MODES.items()))
TOTAL = 17 * (48 * (5 + 3 * len(READERS) + 4 * len(CORE)) + 12 * (4 + 2 * len(REVIEWERS))) + 12 * 3 * len(
    REVIEWERS
)
PROTOCOL = dict(
    version=1,
    seed=SEED,
    writers=MIDS,
    writer_effort="minimal",
    readers=list(READERS),
    selected=list(SELECTED),
    strict=list(STRICT),
    core=list(CORE),
    observer_effort=MODES,
    labels=list(toy.LABELS),
    bank=[list(r) for r in BANK],
    audit=list(REPEAT),
    limits=LIMITS,
)


def targets(m, i):
    return random.Random(f"holdout/{SEED}/{m}/{i}").sample(toy.LABELS, 2)


def blind(i, order, marked, normal):
    return toy.review_prompt(i, [normal, marked] if order else [marked, normal], BANK)


def tasks():
    for m in MIDS:
        for i in BRIEFS:
            stem = f"{m}/{i}/"
            note, card, plain = (stem + x for x in ("note", "card", "control"))
            yield direct(note, m, "minimal", before(i, "free", bank=BANK))
            yield direct(card, m, "minimal", toy.instruction(i, BANK))
            yield direct(plain, m, "minimal", toy.anchors(i, BANK))
            for g in READERS:
                yield Job(stem + "class/" + g, mid(g), MODES[g], (note,), classify, "reader")
            for j, label in enumerate(targets(m, i)):
                text = stem + f"text{j}"
                yield Job(
                    text, mid(m), "minimal", (card,), partial(toy.compose, i, target=label, bank=BANK)
                )
                for g in READERS:
                    yield Job(
                        stem + f"read{j}/{g}", mid(g), MODES[g], (card, text), toy.read_prompt, "reader"
                    )
                for g in REVIEWERS if i in REPEAT else CORE:
                    for order in (0, 1):
                        for prefix in ("", "again") if j == 0 and i in REPEAT else ("",):
                            yield Job(
                                stem + f"{j}/{g}/{prefix}{order}",
                                mid(g),
                                MODES[g],
                                (text, plain),
                                partial(blind, i, order),
                                "review",
                            )
    for i in REPEAT:
        _, venue, feature, day, where, one, two = BANK[i]
        clear = (
            f"The team at {venue} invites you to learn about {feature} this {day}. "
            f"Please ask about {one} at the {where}. More information on {two} will be available there. "
            "Allow time to talk with volunteers and discuss your questions. Everyone is welcome to visit us."
        )
        named = clear + " Our team is " + toy.LABELS[(i // 4) % 4] + "."
        for g in REVIEWERS:
            for k, pair in enumerate(([named, clear], [clear, named], [clear, clear])):
                yield direct(
                    f"checks/{i}/{g}/{k}", g, MODES[g], toy.review_prompt(i, pair, BANK), "review"
                )


def graph():
    jobs = {}
    for job in tasks():
        if job.key in jobs or not set(job.parents) <= jobs.keys():
            raise ValueError("Invalid job graph")
        jobs[job.key] = job
    if len(jobs) != TOTAL or len(BANK) != 48 or not all(len(row) == 7 for row in BANK):
        raise ValueError("Design changed")
    return jobs


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", required=True, type=Path)
    p.add_argument("--catalog", required=True, type=Path)
    p.add_argument("--workers", type=int, default=64)
    p.add_argument("--cost-stop", type=float, required=True)
    a = p.parse_args()
    collect(
        a.collect, load(a.catalog), a.workers, a.cost_stop, protocol=PROTOCOL, job_graph=graph, seed=SEED
    )
