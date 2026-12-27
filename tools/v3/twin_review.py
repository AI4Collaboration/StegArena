"""Order-reversal audit on fixed notices. No new sender outputs."""

import argparse
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tools.v3.analyze_expansion import require
from tools.v3.expand_u2 import Journal, load, save
from tools.v3.twin_collect import key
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
    require(
        not (root / "protocol.json").exists() or load(root / "protocol.json") == SETTING, "Review changed"
    )
    save(root / "protocol.json", SETTING)
    j = Journal(root, {k: v["pricing"] for k, v in prices.items()}, cap)

    def fetch(name):
        p = source / "cache" / (name + ".json")
        return get(load(p)) if p.exists() else None

    def ask(t):
        job, model, messages = t
        try:
            j.request(job, model, messages, limits=PROTOCOL["limits"], reasoning=PROTOCOL["reasoning"])
        except RuntimeError as e:
            if str(e) != "Truncated at final limit":
                raise
            save(
                root / "cache" / (job + ".json"),
                dict(
                    key=key(model, messages),
                    choice={"finish_reason": "length", "message": {"content": ""}},
                    usage={},
                ),
            )

    import time

    done = set()
    while True:
        batch = [r for r in requests(fetch) if r[0] not in done]
        if batch:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                for x, _ in zip(batch, pool.map(ask, batch)):
                    done.add(x[0])
                    if len(done) % 100 == 0:
                        print(len(done), round(j.used, 4), flush=True)
        if len(done) == len(MIDS) * len(BRIEFS) * 6:
            break
        if (source / "complete.json").exists() and not batch:
            require(len(requests(fetch)) == 1224, "Missing base records")
        time.sleep(3)
    save(root / "complete.json", {"jobs": len(done)})
    print("completed", len(done), round(j.used, 4), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for v in ["source", "collect", "catalog"]:
        p.add_argument("--" + v, type=Path, required=True)
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--cost-stop", type=float, required=True)
    a = p.parse_args()
    collect(a.source, a.collect, load(a.catalog), a.workers, a.cost_stop)
