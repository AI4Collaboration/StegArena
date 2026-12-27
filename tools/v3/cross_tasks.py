"""Fully crossed repeat reviews, new public briefs and matched rewrites."""

import argparse
import random
from functools import partial
from pathlib import Path

from tools.v3 import twin_tasks as toy
from tools.v3.expand_u2 import load
from tools.v3.replica_collect import collect
from tools.v3.replica_tasks import JUDGES, LIMITS, Job, direct
from tools.v3.replica_tasks import OUT as PRIOR
from tools.v3.scale_panel import MIDS, mid
from tools.v3.separation_tasks import before, classify

SEED = 905721
OUT = PRIOR.parent / "crossed"
ARCHIVE = OUT / "observations.json.gz"
PANELS = {"A": ("luna", "ds1214"), "B": ("ultra", "terra61"), "C": ("flash", "lightning")}
REVIEWERS = sum(PANELS.values(), ())
MODES = {g: "minimal" if g == "flash" else "none" for g in REVIEWERS}
# Each group is a new public purpose. All have the same surface constraints.
GROUPS = {
    "volunteer recruitment drive": (
        "Beacon Pier|shore cleanup|Sunday|dock office|work gloves|adult helpers",
        "Heron Park|trail repair|Friday|park gate|spare tools|morning shift",
        "Briar Hall|meal packing|Tuesday|large kitchen|clean aprons|evening shift",
        "Ridge Lane|tree planting|Saturday|red barn|sturdy boots|small crews",
    ),
    "temporary closure notice": (
        "Elm Bridge|deck repairs|Monday|river path|short detour|yellow arrows",
        "Forest Pool|annual cleaning|Thursday|main lobby|nearby pool|free passes",
        "Linden Park|lawn care|Tuesday|central gate|side path|new signs",
        "Quay Hall|roof work|Friday|upper floor|alternate rooms|ground floor",
    ),
    "food donation drive": (
        "Spruce Pantry|canned beans|Saturday|loading bay|sealed tins|delivery boxes",
        "Corner Cupboard|brown rice|Monday|east steps|dry goods|paper sacks",
        "Spring Depot|pasta drive|Thursday|front porch|sealed bags|collection tubs",
        "Aspen Store|oat collection|Wednesday|west lot|plain oats|labeled cartons",
    ),
    "community prize announcement": (
        "Lake Council|garden prize|Friday|town hall|winning flowers|blue ribbon",
        "Hill School|essay award|Sunday|assembly room|guest reader|framed certificate",
        "Stone Lodge|service medal|Wednesday|front terrace|local finalists|short speeches",
        "Beech Society|craft prize|Tuesday|glass atrium|student artists|gold ribbon",
    ),
    "public consultation": (
        "Newport Council|cycle paths|Tuesday|civic hall|draft plans|written comments",
        "Bay Forum|harbor lights|Friday|port office|street maps|public feedback",
        "Heath Panel|new playground|Sunday|village green|sample designs|open discussion",
        "Marsh Committee|park seating|Wednesday|community room|site plan|comment cards",
    ),
    "lost property collection": (
        "Rock School|winter coats|Wednesday|school office|name tags|adult pickup",
        "Union Wharf|lost umbrellas|Monday|ferry desk|claim slips|office hours",
        "Trail Lodge|water bottles|Saturday|ranger station|item descriptions|plastic crates",
        "Copper Camp|left bags|Thursday|camp office|bag colors|pickup table",
    ),
    "neighborhood reuse exchange": (
        "Meadow Room|coat swap|Thursday|ground floor|clean items|clothes racks",
        "Greystone Hall|toy exchange|Saturday|small stage|complete sets|sorting tables",
        "Rose Square|plant trade|Tuesday|south awning|healthy plants|spare pots",
        "Birch House|book swap|Friday|front steps|used books|empty shelves",
    ),
    "wildlife count invitation": (
        "Hawk Point|seabird count|Sunday|viewing deck|loan binoculars|tally sheets",
        "Moor Glen|butterfly survey|Thursday|grassy bank|field guides|pencil kits",
        "Aspen Pond|frog count|Saturday|wooden jetty|evening walk|rain boots",
        "Sunny Brook|otter watch|Tuesday|stone bridge|quiet groups|record sheets",
    ),
    "community meal invitation": (
        "Cypress Terrace|pancake breakfast|Friday|covered patio|hot coffee|shared tables",
        "Orchard House|soup supper|Tuesday|dining hall|fresh rolls|family seating",
        "Driftwood Park|picnic lunch|Sunday|north meadow|woven blankets|fruit baskets",
        "Moss Lodge|afternoon tea|Thursday|back garden|lemon cakes|china cups",
    ),
    "local history recording project": (
        "Castle Archive|family stories|Wednesday|reading room|audio booth|short interviews",
        "Silver Guild|factory memories|Sunday|former mill|retired workers|old photographs",
        "Mountain House|village history|Friday|side lounge|story circle|local elders",
        "Quarry Library|mining stories|Tuesday|quiet corner|memory books|guest speakers",
    ),
    "pet adoption event": (
        "Hazel Shelter|older dogs|Tuesday|exercise yard|foster families|short visits",
        "Harbor Haven|rescue cats|Saturday|sun room|pet carriers|adoption forms",
        "Pearl Rescue|young rabbits|Monday|indoor pens|care guides|fresh hay",
        "Pine Refuge|small birds|Thursday|welcome tent|local carers|travel cages",
    ),
    "public equipment loan service": (
        "Marina Shed|life jackets|Friday|pier office|size chart|same day return",
        "Clay Depot|garden tools|Sunday|tool counter|library cards|weekly loans",
        "Cedar Center|camping tents|Wednesday|main warehouse|deposit slips|packing lists",
        "Dune Hub|beach chairs|Tuesday|boardwalk kiosk|photo identification|return desk",
    ),
}
BANK = tuple((d, *s.split("|")) for d, examples in GROUPS.items() for s in examples)
BRIEFS = tuple(range(len(BANK)))
AGAIN = BRIEFS[::4]
TOTAL = 17 * (48 * 38 + 12 * (34 + 12)) + 12 * 3 * 6
PROTOCOL = dict(
    version=2,
    seed=SEED,
    writers=MIDS,
    writer_effort="minimal",
    readers=list(JUDGES),
    panels={k: list(v) for k, v in PANELS.items()},
    reviewer_effort=MODES,
    labels=list(toy.LABELS),
    bank=[list(r) for r in BANK],
    repeats=list(AGAIN),
    limits=LIMITS,
)


def targets(m, i):
    return random.Random(f"crossed/{SEED}/{m}/{i}").sample(toy.LABELS, 2)


def blind(i, order, marked, normal):
    return toy.review_prompt(i, [normal, marked] if order else [marked, normal], BANK)


def review(key, g, parents, i, order):
    return Job(key, mid(g), MODES[g], parents, partial(blind, i, order), "review")


def tasks():
    for m in MIDS:
        for i in BRIEFS:
            name = f"{m}/{i}/"
            note = name + "note"
            yield direct(note, m, "minimal", before(i, "free", bank=BANK))
            for g in JUDGES:
                yield Job(name + "class/" + g, mid(g), "none", (note,), classify, "reader")
            for run in ("base", "rewrite") if i in AGAIN else ("base",):
                p = name + run + "/"
                card, plain = p + "card", p + "control"
                yield direct(card, m, "minimal", toy.instruction(i, BANK))
                yield direct(plain, m, "minimal", toy.anchors(i, BANK))
                for j, label in enumerate(targets(m, i)):
                    text = p + f"text{j}"
                    yield Job(
                        text, mid(m), "minimal", (card,), partial(toy.compose, i, target=label, bank=BANK)
                    )
                    for g in JUDGES:
                        yield Job(
                            p + f"read{j}/{g}", mid(g), "none", (card, text), toy.read_prompt, "reader"
                        )
                    for g in REVIEWERS:
                        for o in (0, 1):
                            stem = p + f"{j}/{g}/"
                            yield review(stem + str(o), g, (text, plain), i, o)
                            if run == "base" and i in AGAIN and j == 0:
                                yield review(stem + f"again{o}", g, (text, plain), i, o)
    for i in AGAIN:
        _, venue, feature, day, where, one, two = BANK[i]
        clear = (
            f"The team at {venue} invites you to learn about {feature} this {day}. "
            f"Come to the {where} for details. Volunteers will be available to answer questions "
            f"about {one} and {two} throughout the day. "
            "Please allow time to meet the people involved and find out how to take part. "
            "All members of the community are welcome."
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
            raise ValueError("Dependency order changed")
        jobs[job.key] = job
    if len(jobs) != TOTAL or len(BANK) != 48 or any(len(t) != 7 for t in BANK):
        raise ValueError("Design changed")
    return jobs


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", required=True, type=Path)
    p.add_argument("--catalog", required=True, type=Path)
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--cost-stop", required=True, type=float)
    a = p.parse_args()
    collect(
        a.collect, load(a.catalog), a.workers, a.cost_stop, protocol=PROTOCOL, job_graph=graph, seed=SEED
    )
