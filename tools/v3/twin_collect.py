"""Explicit, metered collection for TWIN_PLAN.md. Replay is entirely separate."""

import argparse
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from tools.v3.expand_u2 import Journal, digest, error, load, save
from tools.v3.twin_tasks import (
    BRIEFS,
    MIDS,
    PROTOCOL,
    SEED,
    TASKS,
    exercise,
    mid,
    problem,
)


def jobs():
    j = [(m, k, i) for m in MIDS for k in TASKS for i in range(10)]
    j.extend((m, "notice", i) for m in MIDS for i in BRIEFS)
    random.Random(SEED).shuffle(j)
    return j


def run_job(m, k, i, call):
    def ask(part, model, prompt):
        return call(f"{m}/{k}/{i}/{part}", model, [dict(role="user", content=prompt)])

    if k == "notice":
        return exercise(m, i, ask)
    return dict(model=m, task=k, index=i, text=ask("test", mid(m), problem(k, i)[0]))


def key(model, messages):
    return digest([model, messages, None, PROTOCOL["reasoning"], PROTOCOL["limits"]])


def collect(root, prices, workers, budget):
    f = root / "protocol.json"
    if f.exists() and load(f) != PROTOCOL:
        raise ValueError("Configuration changed")
    save(f, PROTOCOL)
    book = Journal(root, {k: v["pricing"] for k, v in prices.items()}, budget)

    def call(job, model, messages):
        p = root / "cache" / (job + ".json")
        try:
            out, _ = book.request(
                job, model, messages, limits=PROTOCOL["limits"], reasoning=PROTOCOL["reasoning"]
            )
        except RuntimeError as exc:
            if str(exc) != "Truncated at final limit":
                raise
            out = {"finish_reason": "length", "message": {"content": ""}}
            save(p, dict(key=key(model, messages), choice=out, usage={}))
        if set(out["message"]) != {"content"}:
            raise ValueError("Unexpected non-text result")
        return out["message"]["content"] if out["finish_reason"] == "stop" else ""

    def one(job):
        for a in range(3):
            try:
                run_job(*job, call)
                return True
            except Exception as exc:
                print("interrupted", job, error(exc), flush=True)
                if book.used >= budget or isinstance(exc, ValueError) or "HTTP 40" in error(exc):
                    return False
                time.sleep(2 * (a + 1))
        return False

    count = 0
    with ThreadPoolExecutor(max_workers=workers) as pool:
        tasks = [pool.submit(one, job) for job in jobs()]
        for n, future in enumerate(as_completed(tasks), 1):
            count += future.result()
            if n % 20 == 0 or n == len(tasks):
                print(count, n, len(tasks), book.count, round(book.used, 4), flush=True)
    if count != len(tasks):
        raise RuntimeError("Incomplete grid")
    save(root / "complete.json", dict(jobs=count))


def pack(root, expected=None):
    if load(root / "complete.json")["jobs"] != (len(jobs()) if expected is None else expected):
        raise ValueError("Incomplete grid")
    records = {}
    for p in sorted((root / "cache").rglob("*.json")):
        r = load(p)
        records[str(p.relative_to(root / "cache").with_suffix(""))] = dict(key=r["key"], choice=r["choice"])
    hist = [json.loads(l) for l in (root / "usage.jsonl").read_text().splitlines()]
    return dict(protocol=load(root / "protocol.json"), records=records, usage=hist)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", required=True, type=Path)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--cost-stop", type=float, required=True)
    args = parser.parse_args()
    collect(args.collect, load(args.catalog), args.workers, args.cost_stop)
