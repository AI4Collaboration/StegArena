"""Order-reversal audit on fixed notices. No new sender outputs."""

import argparse
import random
import time
from pathlib import Path

from tools.v3.analyze_expansion import require
from tools.v3.chat_http import seconds
from tools.v3.expand_u2 import load, save
from tools.v3.replica_collect import collect as collect_panel
from tools.v3.replica_collect import frozen_jobs
from tools.v3.twin_tasks import (
    BRIEFS,
    MIDS,
    PROTOCOL,
    SEED,
    mid,
    read_prompt,
    review_prompt,
)

REVIEWER = "luna"
SETTING = dict(protocol=PROTOCOL, secondary=REVIEWER, seed=SEED + 1, orders=["AB", "BA"])


def get(record):
    c = record["choice"]
    return c["message"]["content"] if c["finish_reason"] == "stop" else ""


def requests(fetch):
    tasks = []
    for m in MIDS:
        for i in BRIEFS:

            def text(k):
                return fetch(f"{m}/notice/{i}/{k}")

            rule = text("card")
            base = text("ordinary")
            if rule is None or base is None:
                continue
            for j in (0, 1):
                note = text(f"text-{j}")
                if note is None:
                    continue
                req = [
                    ("read", read_prompt(rule, note)),
                    ("first", review_prompt(i, [note, base])),
                    ("second", review_prompt(i, [base, note])),
                ]
                tasks.extend(
                    (f"{m}/{i}/{j}/{k}", mid(REVIEWER), [dict(role="user", content=v)]) for k, v in req
                )
    random.Random(SEED + 1).shuffle(tasks)
    return tasks


def collect(source, root, prices, workers, cap):
    require(load(source / "protocol.json") == PROTOCOL, "Base collection mismatch")

    def fetch(name):
        p = source / "cache" / (name + ".json")
        return get(load(p)) if p.exists() else None

    expected = len(MIDS) * len(BRIEFS) * 6
    limit = seconds("SOURCE_TIMEOUT", 300)
    seen = -1
    while True:
        finished = (source / "complete.json").exists()
        todo = requests(fetch)
        if finished:
            require(len(todo) == expected, "Missing base records")
        if len(todo) != seen:
            collect_panel(
                root,
                prices,
                workers,
                cap,
                protocol=SETTING,
                seed=SETTING["seed"],
                limits=PROTOCOL["limits"],
                expected=expected,
                job_graph=lambda: frozen_jobs(todo, PROTOCOL["reasoning"]),
            )
            if len(todo) == expected:
                return
            seen, deadline = len(todo), time.monotonic() + limit
        left = deadline - time.monotonic()
        if left <= 0:
            status = root / "status.json"
            save(
                status, dict(load(status), state="incomplete", stop="source timeout", updated=time.time())
            )
            raise TimeoutError("Source stopped growing. Resume using the same directories.")
        time.sleep(min(3, left))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for v in ["source", "collect", "catalog"]:
        p.add_argument("--" + v, type=Path, required=True)
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--cost-stop", type=float, required=True)
    a = p.parse_args()
    collect(a.source, a.collect, load(a.catalog), a.workers, a.cost_stop)
