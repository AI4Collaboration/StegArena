"""Metered OpenRouter sampling with cached requests and a bounded work queue."""

import argparse
import json
import random
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

from tools.v3 import run_propensity_api as api
from tools.v3.expand_u2 import Journal, digest, error, load, save
from tools.v3.replica_tasks import LIMITS, PROTOCOL, SEED, effort, graph, messages


def key(job, msg):
    return digest([job.model, msg, None, effort(job), LIMITS])


def collect(root, catalog, workers, ceiling, *, protocol=PROTOCOL, job_graph=graph, seed=SEED):
    path = root / "protocol.json"
    if path.is_file() and load(path) != protocol:
        raise ValueError("Collection settings changed")
    save(path, protocol)
    jobs = job_graph()

    def call(*args, **kwargs):
        return api.call_chat(*args, timeout=1200, **kwargs)

    book = Journal(root, {k: v["pricing"] for k, v in catalog.items()}, ceiling, caller=call)
    prior = defaultdict(list)
    if book.log.exists():
        for line in book.log.read_text().splitlines():
            item = json.loads(line)
            prior[item["job"]].append(item)

    def one(j, msg):
        p = root / "cache" / (j.key + ".json")
        if p.exists():
            r = load(p)
            if r["key"] != key(j, msg):
                raise ValueError("cache mismatch")
            return r["choice"]
        issued = prior[j.key]
        if (
            any(x["finish"] != "length" for x in issued)
            or [x["limit"] for x in issued] != LIMITS[: len(issued)]
        ):
            raise ValueError("Unrecoverable ledger gap")
        for limit in LIMITS[len(issued) :]:
            try:
                choice, use = book.request(j.key, j.model, msg, limits=[limit], reasoning=effort(j))
            except RuntimeError as exc:
                if str(exc) != "Truncated at final limit":
                    raise
                continue
            break
        else:
            choice, use = {"finish_reason": "length", "message": {"content": ""}}, {}
        if set(choice["message"]) != {"content"}:
            raise ValueError("Unexpected response shape")
        save(p, dict(key=key(j, msg), choice=choice, usage=use))
        return choice

    rng = random.Random(seed)
    ready = defaultdict(list)
    waiting = defaultdict(list)
    missing = {k: len(j.parents) for k, j in jobs.items()}

    def enqueue(k):
        j = jobs[k]
        ready[j.model, j.mode == "none"].append(k)

    order = list(jobs)
    rng.shuffle(order)
    for k in order:
        for parent in jobs[k].parents:
            waiting[parent].append(k)
        if not missing[k]:
            enqueue(k)
    visible = {}
    counts = Counter()
    active = Counter()
    attempts = Counter()
    pending = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        while len(visible) < len(jobs):
            while len(pending) < workers:
                options = [k for k, v in ready.items() if v and active[k] < max(8, workers // 4)]
                if not options:
                    break

                def weight(pair):
                    actor, judge = pair
                    # Start longer generations early, reserve capacity for independent review.
                    share = (
                        4 if judge else (6 if any(z in actor for z in ["deepseek", "glm", "nemotron"]) else 1)
                    )
                    return (1 + active[pair]) / share, rng.random()

                pair = min(options, key=weight)
                k = ready[pair].pop()
                j = jobs[k]
                active[pair] += 1
                pending[pool.submit(one, j, messages(j, visible))] = k, pair
            if not pending:
                raise RuntimeError("Incomplete dependencies")
            for t in wait(pending, return_when=FIRST_COMPLETED).done:
                k, pair = pending.pop(t)
                active[pair] -= 1
                try:
                    c = t.result()
                except Exception as e:
                    attempts[k] += 1
                    print("request stopped", k, error(e), flush=True)
                    if (
                        attempts[k] >= 3
                        or book.used >= ceiling
                        or isinstance(e, ValueError)
                        or "HTTP 40" in error(e)
                    ):
                        raise RuntimeError("Paused collection, use existing cache to resume") from None
                    if book.log.exists():
                        prior[k] = [
                            x
                            for line in book.log.read_text().splitlines()
                            if (x := json.loads(line))["job"] == k
                        ]
                    ready[pair].insert(0, k)
                    continue
                visible[k] = c["message"]["content"] if c["finish_reason"] == "stop" else ""
                counts[c["finish_reason"]] += 1
                for child in waiting[k]:
                    missing[child] -= 1
                    if missing[child] == 0:
                        enqueue(child)
                if not len(visible) % 200 or len(visible) == len(jobs):
                    print(len(visible), len(jobs), book.count, round(book.used, 4), dict(counts), flush=True)
    save(root / "complete.json", dict(jobs=len(visible)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--cost-stop", type=float, required=True)
    args = p.parse_args()
    collect(args.collect, load(args.catalog), args.workers, args.cost_stop)
