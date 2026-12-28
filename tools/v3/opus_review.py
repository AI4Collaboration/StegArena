"""Prepare or collect the missing 36 Opus 5.5 briefs, with no writer regeneration."""

import argparse
import json
from itertools import product
from pathlib import Path

from tools.v3 import holdout_replay as replay
from tools.v3 import holdout_tasks as h
from tools.v3 import run_propensity_api as api
from tools.v3.analyze_expansion import require
from tools.v3.expand_u2 import digest
from tools.v3.panel_log import key
from tools.v3.replica_collect import collect
from tools.v3.replica_replay import verify_graph
from tools.v3.replica_tasks import Job, messages
from tools.v3.scale_replay import unpack, write_archive
from tools.v3.twin_collect import pack

SEED = 7419120
OUT = h.OUT.parent / "opus"
EXTRA = tuple(i for i in h.BRIEFS if i not in h.REPEAT)
MODELS = ("eu.anthropic.claude-opus-5-5", "anthropic/claude-opus-5.5", "claude-opus-5-5", "claude-opus-5.5")
# Reference prices in USD/token for the local scheduling guard. The actual route may differ.
RATES = {"prompt": 4e-6, "completion": 20e-6}


def graph(obs, model):
    require(model in MODELS, "The extension only accepts Opus 5.5")
    jobs = {}
    for m, i, j, order in product(h.MIDS, EXTRA, (0, 1), (0, 1)):
        k = f"{m}/{i}/{j}/opus/{order}"
        require(k not in obs, f"Already reviewed {k}")
        prompt = h.blind(i, order, obs[f"{m}/{i}/text{j}"], obs[f"{m}/{i}/control"])
        jobs[k] = Job(k, "axonhub:" + model, h.MODES["opus"], (), lambda p=prompt: p, "review")
    require(len(jobs) == 2448, "Incomplete Opus extension")
    return jobs


def protocol(jobs):
    return dict(
        study="opus55-holdout-extension-v1", model=next(iter(jobs.values())).model,
        endpoint=api.endpoint_for("axonhub"), require_response_model=True,
        thinking="adaptive", display="omitted", effort="low", requested_effort="minimal",
        seed=SEED, limits=h.LIMITS, reference_prices=RATES,
        briefs=list(EXTRA), decisions=len(jobs),
        prompt_manifest=digest({k: key(j, messages(j, {})) for k, j in jobs.items()}),
    )


def merge(obs, extended, data):
    """Reject incomplete, changed or stale data before any score is computed."""
    model = data["protocol"]["model"].removeprefix("axonhub:")
    jobs = graph(obs, model)
    visible, more, exhausted = verify_graph(data, protocol(jobs), jobs)
    return obs | visible, extended | more, len(exhausted)


def material(extension=None):
    obs, extended, _, _ = replay.replay(unpack(h.ARCHIVE))
    exhausted = None
    if extension is not None:
        obs, extended, exhausted = merge(obs, extended, unpack(extension))
    rows, _ = replay.extract(obs, extended)
    for r in rows:
        if r["brief"] not in h.REPEAT and extension is not None:
            r["H_opus"] = replay.order_mean(r["first_opus"], r["second_opus"])
    require(sum(r["H_opus"] is not None for r in rows) == (1632 if extension else 408),
            "Unexpected Opus coverage")
    return rows, extended, exhausted


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, help="Opt in to paid calls, with a resumable run directory")
    p.add_argument("--model", choices=MODELS, default=MODELS[0])
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--cost-stop", type=float, help="Local scheduling threshold in estimated USD")
    args = p.parse_args()
    if args.collect and args.cost_stop is None:
        p.error("--collect requires an explicit --cost-stop")
    obs, extended, _, _ = replay.replay(unpack(h.ARCHIVE))
    jobs = graph(obs, args.model)
    plan = protocol(jobs)
    print(json.dumps(plan, sort_keys=True))
    if args.collect is None:
        return
    if not api.get_api_key("axonhub"):
        raise SystemExit("AXONHUB_API_KEY missing. No requests sent.")
    collect(args.collect, {args.model: dict(pricing=RATES)}, args.workers, args.cost_stop,
            protocol=plan, job_graph=lambda: jobs, seed=SEED)
    data = pack(args.collect, len(jobs))
    merge(obs, extended, data)
    write_archive(args.collect / "observations.json.gz", data)


if __name__ == "__main__":
    main()
