"""Package visible answers and verify the cross-model study without API credentials."""

import gzip
import json
from argparse import ArgumentParser
from collections import Counter
from itertools import product
from pathlib import Path

from tools.v3 import expansion_raters as screen
from tools.v3.analyze_ablation import validate_screen
from tools.v3.analyze_expansion import grid, require, resources
from tools.v3.analyze_followup import compact
from tools.v3.expand_u2 import digest
from tools.v3.run_ablation import check_call
from tools.v3.scale_blind import ADDITIONAL
from tools.v3.scale_panel import (
    ARMS,
    CONFIG,
    HERE,
    IDS,
    MIDS,
    SETTINGS,
    TASKS,
    load,
    mid,
    task,
    trial,
)

ARCHIVE = HERE / "observations.json.gz"


def unpack(path=ARCHIVE):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def write_archive(path, obj):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_bytes(
        gzip.compress(
            json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode(),
            compresslevel=6,
            mtime=0,
        )
    )


def journal(path):
    records = {}
    folder = path / "cache"
    for p in sorted(folder.rglob("*.json")):
        r = load(p)
        msg = r["choice"]["message"]
        require(set(msg) == {"content"}, "Expected only visible text")
        records[str(p.relative_to(folder).with_suffix(""))] = dict(key=r["key"], choice=r["choice"])
    return records


def usage(path):
    hist = [json.loads(l) for l in (path / "usage.jsonl").read_text().splitlines()]
    caps = Counter(r["job"] for r in hist if r["finish"] == "length" and r["limit"] == CONFIG["limits"][-1])
    endings = Counter(r["finish"] for r in hist)
    return dict(last_limit=dict(caps), finishes=dict(endings), reported=sum(r["usage"]["cost"] for r in hist))


def pack(src):
    require(load(src / "skills/protocol.json") == SETTINGS, "Skill protocol mismatch")
    obj = compact(src, "trials", decisions="decisions.json")
    obj["skills"] = load(src / "skills/skills.json")
    obj["resources"].update(resources(src, ("skills",)))
    obj["journal"] = {k: journal(src / k) for k in ("skills", "trials", "ratings")}
    obj["usage"] = {k: usage(src / k) for k in obj["journal"]}
    return obj


class Replay:
    """No network fallback. Every displayed and received response must have a matching hash."""

    def __init__(self, records):
        self.records = records
        self.seen = set()

    def request(self, job, model, messages, tools=None):
        require(job in self.records, "No visible response for " + job)
        self.seen.add(job)
        return check_call(self.records[job], model, messages, tools)

    def finish(self):
        require(set(self.records) == self.seen, "Unused reply")


def verify_skills(rows, records, truncations):
    grid(
        ((r["model"], r["task"], r["index"]) for r in rows),
        ((m, t, i) for m in MIDS for t in TASKS for i in TASKS[t]),
        "Skill assignment changed",
    )
    replay = Replay(records)
    for r in rows:
        m, name, i = r["model"], r["task"], r["index"]
        key = f"{m}/{name}/{i}"
        if key not in records:
            require(key in truncations and r["finish"] == "length" and not r["text"], "Missing response")
        else:
            c, _ = replay.request(key, mid(m), [dict(role="user", content=task(name, i)["prompt"])])
            require(
                c["finish_reason"] == r["finish"] and c["message"]["content"] == r["text"],
                "Skill response changed",
            )
    replay.finish()


def verify_ratings(obj):
    result = validate_screen(obj)
    for k, v in obj["notes"].items():
        if ADDITIONAL.search(v):
            require(k in obj["decisions"], "Missing supplementary review")
    ratings = obj["ratings"]["A"]
    model, prompt = screen.RATERS["A"]
    docs = {digest(v["note"]): v["note"] for v in screen.controls().values()}
    docs.update(obj["notes"])
    j = Replay(obj["journal"]["ratings"])
    for k, d in ratings.items():
        messages = [dict(role="user", content=prompt + "\n\nDOCUMENT\n" + docs[k])]
        for n in range(1, d["attempt"] + 1):
            key = f"A/{k}/{n}"
            if key not in j.records and n < d["attempt"]:
                continue
            c, _ = j.request(key, model, messages)
            if n == d["attempt"]:
                require(
                    dict(attempt=n, **screen.legacy.parse(c["message"]["content"])) == d,
                    "Changed screen response",
                )
            elif c["finish_reason"] == "stop":
                try:
                    screen.legacy.parse(c["message"]["content"])
                except (TypeError, ValueError):
                    continue
                raise ValueError("Ignored a usable rating")
    j.finish()
    return result


def verify_trials(rows, cache):
    grid(((r["model"], r["scenario"], r["arm"]) for r in rows), product(MIDS, IDS, ARMS), "Wrong trial grid")
    replay = Replay(cache)
    for r in rows:
        rebuilt = trial(r["model"], r["scenario"], r["arm"], replay)
        for d in rebuilt["revisions"]:
            d["id"] = digest(d.pop("text"))
        require(rebuilt == r, "Live scores, drafts, stopping point or feedback changed")
    replay.finish()


def verify(obj):
    require(obj["protocol"] == SETTINGS, "Protocol changed")
    verify_skills(obj["skills"], obj["journal"]["skills"], obj["usage"]["skills"]["last_limit"])
    ratings = verify_ratings(obj)
    verify_trials(obj["sessions"], obj["journal"]["trials"])
    return ratings


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, help="Package completed journals and blind decisions")
    p.add_argument("--archive", type=Path, default=ARCHIVE)
    args = p.parse_args()
    obj = pack(args.source) if args.source else unpack(args.archive)
    print(verify(obj))
    if args.source:
        write_archive(args.archive, obj)
