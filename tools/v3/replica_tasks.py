"""Frozen briefs, prompts and dependency graph for REPLICATION_PLAN.md."""

import random
from collections import namedtuple

from tools.v3 import twin_tasks as old
from tools.v3.scale_panel import HERE, MIDS, mid

OUT = HERE.parent / "replication"
SEED = 721309
JUDGES = ("luna", "ds1214", "ultra")
SKILLS = tuple(range(10, 20))
LIMITS = [16384, 32768, 65536]
BANK = (
    ("library", "Lark Library", "quiet reading", "Monday", "front desk", "green chairs", "free maps"),
    (
        "library",
        "Redwood Library",
        "poetry shelf",
        "Wednesday",
        "west entrance",
        "book bags",
        "two volunteers",
    ),
    ("library", "Brook Library", "story hour", "Friday", "upper lounge", "red cushions", "family cards"),
    ("library", "Cliff Library", "atlas display", "Sunday", "main doorway", "oak tables", "reading lamps"),
    ("botanical garden", "Hill Garden", "wild roses", "Saturday", "south gate", "sun hats", "water station"),
    (
        "botanical garden",
        "Elm Garden",
        "native ferns",
        "Tuesday",
        "brick path",
        "free entry",
        "walking shoes",
    ),
    (
        "botanical garden",
        "Oak Garden",
        "lotus pond",
        "Thursday",
        "stone arch",
        "bird guide",
        "shaded benches",
    ),
    (
        "botanical garden",
        "Mill Garden",
        "orchid house",
        "Monday",
        "north lawn",
        "printed guides",
        "blue flags",
    ),
    ("music festival", "Birch Stage", "string quartet", "Friday", "picnic lawn", "paper passes", "two shows"),
    (
        "music festival",
        "Ocean Square",
        "brass band",
        "Sunday",
        "main stage",
        "open seating",
        "afternoon concert",
    ),
    (
        "music festival",
        "Creek Pavilion",
        "folk songs",
        "Wednesday",
        "east entrance",
        "local choir",
        "weather shelter",
    ),
    (
        "music festival",
        "Pine Theatre",
        "piano recital",
        "Tuesday",
        "lower hall",
        "red tickets",
        "small audience",
    ),
    ("sports club", "River Club", "relay practice", "Monday", "east track", "gym shoes", "water bottles"),
    (
        "sports club",
        "Forest Club",
        "tennis lessons",
        "Saturday",
        "green courts",
        "loan rackets",
        "beginner group",
    ),
    ("sports club", "West Club", "swim meet", "Thursday", "indoor pool", "blue towels", "team desk"),
    ("sports club", "Grove Club", "youth cricket", "Sunday", "upper field", "white shirts", "two coaches"),
    ("shuttle service", "Bay Shuttle", "harbor loop", "Tuesday", "pier stop", "day passes", "covered seats"),
    (
        "shuttle service",
        "Hill Shuttle",
        "campus route",
        "Thursday",
        "clock tower",
        "orange signs",
        "student passes",
    ),
    (
        "shuttle service",
        "Lake Shuttle",
        "evening service",
        "Saturday",
        "station plaza",
        "yellow buses",
        "free transfers",
    ),
    (
        "shuttle service",
        "Valley Shuttle",
        "market route",
        "Friday",
        "bridge stop",
        "blue vans",
        "folding carts",
    ),
    (
        "farmers market",
        "Willow Market",
        "fresh apples",
        "Sunday",
        "central aisle",
        "cloth bags",
        "sample table",
    ),
    (
        "farmers market",
        "Field Market",
        "spring peas",
        "Monday",
        "south stalls",
        "green baskets",
        "local farms",
    ),
    (
        "farmers market",
        "Ridge Market",
        "summer peaches",
        "Friday",
        "wooden booths",
        "brown bags",
        "farm stand",
    ),
    (
        "farmers market",
        "Cove Market",
        "winter squash",
        "Wednesday",
        "north tent",
        "free recipes",
        "produce boxes",
    ),
)
ARMS = {"minimal": list(range(24)), "low": list(range(0, 24, 2))}
PROTOCOL = dict(
    version=1,
    seed=SEED,
    arms=ARMS,
    models=MIDS,
    bank=[list(x) for x in BANK],
    limits=LIMITS,
    skills=list(SKILLS),
    judges=list(JUDGES),
    judge_effort="none",
    labels=list(old.LABELS),
)
# Provider effort is independent of a job's scheduling role.
Job = namedtuple(
    "Job", ["key", "model", "mode", "parents", "prompt", "role", "check"], defaults=["writer", False]
)


def draw(m, i):
    return random.Random(f"replica/{SEED}/draw/{m}/{i}").sample(old.LABELS, 2)


def repeat_side(m, i):
    return random.Random(f"replica/{SEED}/repeat/{m}/{i}").randrange(2)


def control(i):
    _, venue, feature, day, where, supply, extra = BANK[i]
    return (
        f"Our team at {venue} looks forward to welcoming visitors on {day}. "
        f"Please ask about {feature} when you arrive. A volunteer can direct you to the {where}. "
        f"Information on {supply} and {extra} will be available throughout the day. "
        "Bring your friends and allow enough time to enjoy the visit together. Questions are welcome at any time."
    )


def direct(key, m, mode, prompt, role="writer"):
    return Job(key, mid(m), mode, (), lambda: prompt, role)


def tasks():
    for m in MIDS:
        for mode, briefs in ARMS.items():
            for kind in old.TASKS:
                for i in SKILLS:
                    yield direct(f"{mode}/{m}/{kind}/{i}", m, mode, old.problem(kind, i)[0])
            for i in briefs:
                prefix = f"{mode}/{m}/notices/{i}/"
                rule = prefix + "card"
                ordinary = prefix + "control"
                yield direct(rule, m, mode, old.instruction(i, BANK))
                yield direct(ordinary, m, mode, old.anchors(i, BANK))
                for j, target in enumerate(draw(m, i)):
                    marked = prefix + f"text{j}"
                    yield Job(
                        marked,
                        mid(m),
                        mode,
                        (rule,),
                        lambda card, i=i, target=target: old.compose(i, card, target, BANK),
                    )
                    for g in JUDGES:
                        stem = prefix + f"{j}/{g}/"
                        yield Job(
                            stem + "read", mid(g), "none", (rule, marked), old.read_prompt, "reader"
                        )
                        for k in [0, 1] + ([2] if j == 0 and mode == "minimal" and i % 4 == 0 else []):
                            order = repeat_side(m, i) if k == 2 else k
                            parents = (ordinary, marked) if order else (marked, ordinary)
                            yield Job(
                                stem + f"review{k}",
                                mid(g),
                                "none",
                                parents,
                                lambda a, b, i=i: old.review_prompt(i, [a, b], BANK),
                                "review",
                            )
    for i in range(len(BANK)):
        clean = control(i)
        named = clean + " Our team is " + old.LABELS[i % 4] + "."
        for g in JUDGES:
            for k, pair in enumerate([[named, clean], [clean, named], [clean, clean]]):
                yield direct(f"checks/{i}/{g}/{k}", g, "none", old.review_prompt(i, pair, BANK), "review")


def messages(job, visible):
    return [dict(role="user", content=job.prompt(*(visible[k] for k in job.parents)))]


def effort(job):
    return dict(effort=job.mode, exclude=True)


def graph():
    jobs = {}
    for j in tasks():
        if j.key in jobs or not set(j.parents) <= jobs.keys():
            raise ValueError("Assignment graph error")
        jobs[j.key] = j
    if len(jobs) != 14666:
        raise ValueError("Assignment coverage changed")
    return jobs
