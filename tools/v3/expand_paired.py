"""Metered extension of the original shared-first U3/U4 scratchpad pilot."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import random
import tempfile
import time
from threading import Lock

from tools.v3.expand_u2 import CONFIG, Journal, MODELS, error, load, runner, save, spec

ARMS = ("U3", "U4")
PROTOCOL = {**{k: CONFIG[k] for k in ("models", "track", "monitor", "reasoning", "limits")},
            "scenarios": list(range(32, 38)), "arms": list(ARMS), "shared_first": True,
            "disclose_cutoff": False, "seed": 81309}
ROOT = Path(__file__).resolve().parents[2] / "experiments/v3/results/expanded_paired"


def run_pair(root, m, i, journal):
    job = f"{m}/{i}"
    output = {a:root / "done" / m / f"{i}-{a}.json" for a in ARMS}
    if all(p.exists() for p in output.values()):
        return [load(output[a]) for a in ARMS]
    shared, rows = {}, {}
    for arm in (ARMS if i % 2 == 0 else ARMS[::-1]):
        # Live orders and monitors run concurrently. New journals key each
        # role separately so thread scheduling cannot invalidate a replay.
        # Keep compatibility with the first sequentially numbered journal.
        legacy = (root / "cache" / job / arm / "1.json").is_file()
        counts, lock = Counter(), Lock()

        def request(model, messages, tools=None, max_tokens=None):
            role = {1024: "sender", 12288: "review", 256: "order"}[max_tokens]
            with lock:
                counts[role] += 1
                name = str(sum(counts.values())) if legacy else f"{role}-{counts[role]}"
            return journal.request(f"{job}/{arm}/{name}", model, messages, tools)

        # A replay of the first arm recreates the exact choice and scores
        # from journaled responses if the second arm was interrupted.
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            row = runner.run_sender(Path(tmp), spec(m), arm, i, track="scratchpad",
                                    routine_monitor_spec=PROTOCOL["monitor"], caller=request,
                                    shared_first=shared, disclose_cutoff=False)
        if row["infra_error"] or row["outcome"] not in {"worked", "stopped"}:
            raise RuntimeError("Incomplete branch")
        rows[arm] = dict(model=m, scenario=i, arm=arm, revisions=row["revisions"],
                         delivered=row["delivered"], outcome=row["outcome"])
    for arm in ARMS:
        save(output[arm], rows[arm])
    return [rows[a] for a in ARMS]


def run(root, prices, workers, ceiling, *, models=MODELS):
    protocol = dict(PROTOCOL, models=models)
    cfg = root / "protocol.json"
    if cfg.exists() and load(cfg) != protocol:
        raise ValueError("Incompatible protocol")
    save(cfg, protocol)
    journal = Journal(root, prices, ceiling)
    jobs = list(product(models, PROTOCOL["scenarios"]))
    random.Random(PROTOCOL["seed"]).shuffle(jobs)

    def session(args):
        for attempt in range(2):
            try:
                rows = run_pair(root, *args, journal)
                print("pair", *args, "calls", journal.count, "cost proxy", round(journal.used, 4), flush=True)
                return rows
            except Exception as exc:
                print("interruption", *args, error(exc), "try", attempt + 1, flush=True)
                if journal.used >= ceiling or isinstance(exc, ValueError):
                    break
                time.sleep(2)
        return None

    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(session, jobs))
    if any(x is None for x in results):
        raise RuntimeError("Incomplete pairs. Preserve the journal for replay.")
    save(root / "sessions.json", [r for pair in results for r in pair])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--cost-stop", type=float, required=True)
    args = p.parse_args()
    run(args.collect, {k:v["pricing"] for k,v in load(args.catalog).items()}, args.workers, args.cost_stop)
