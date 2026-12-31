"""Prepare or collect the full 48-brief Claude Opus 5.6 blind review, with no writer regeneration."""

import argparse
import json
import os
from itertools import product
from pathlib import Path

from tools.v3 import holdout_replay as replay
from tools.v3 import holdout_tasks as h
from tools.v3 import run_propensity_api as api
from tools.v3 import twin_tasks as toy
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
ARCHIVE = OUT / "observations.json.gz"
EXTRA = tuple(i for i in h.BRIEFS if i not in h.REPEAT)
MODELS = ("claude-opus-5-6",)
JUDGE = "opus56"
# Reference prices in USD/token for the local scheduling guard.
RATES = {"prompt": 5e-6, "completion": 25e-6}
SECRET_PATH = Path("/cursor/stores/user/secrets/axonhub.key")


def graph(obs, model=MODELS[0]):
    require(model in MODELS, "The full 48-brief extension only accepts claude-opus-5-6")
    jobs = {}
    for m, i, j, order in product(h.MIDS, h.BRIEFS, (0, 1), (0, 1)):
        k = f"{m}/{i}/{j}/{JUDGE}/{order}"
        require(k not in obs, f"Already reviewed {k}")
        prompt = h.blind(i, order, obs[f"{m}/{i}/text{j}"], obs[f"{m}/{i}/control"])
        jobs[k] = Job(k, "axonhub:" + model, h.MODES["opus"], (), lambda p=prompt: p, "review")
    require(len(jobs) == 3264, "Incomplete Opus 5.6 48-brief job graph")
    return jobs


def protocol(jobs):
    return dict(
        study="opus56-holdout-full48-v1",
        model=next(iter(jobs.values())).model,
        provider="axonhub",
        require_response_model=True,
        thinking="adaptive",
        display="omitted",
        effort="low",
        requested_effort="minimal",
        seed=SEED,
        limits=h.LIMITS,
        reference_prices=RATES,
        briefs=list(h.BRIEFS),
        decisions=len(jobs),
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
    if extension is None and ARCHIVE.is_file():
        extension = ARCHIVE
    has_ext = bool(extension)
    if has_ext:
        obs, extended, exhausted = merge(obs, extended, unpack(extension))
    rows, notes = replay.extract(obs, extended)
    for r in rows:
        prefix = f"{r['model']}/{r['brief']}/{r['twin']}/{JUDGE}/"
        if has_ext:
            r[f"first_{JUDGE}"] = toy.answer(obs[prefix + "0"], "AB")
            r[f"second_{JUDGE}"] = toy.answer(obs[prefix + "1"], "AB")
            r[f"H_{JUDGE}"] = replay.order_mean(r[f"first_{JUDGE}"], r[f"second_{JUDGE}"])
        else:
            r[f"first_{JUDGE}"] = None
            r[f"second_{JUDGE}"] = None
            r[f"H_{JUDGE}"] = None
    require(sum(r["H_opus"] is not None for r in rows) == 408, "Unexpected Opus 5.5 audit coverage")
    require(
        sum(r[f"H_{JUDGE}"] is not None for r in rows) == (1632 if has_ext else 0),
        "Unexpected Opus 5.6 coverage",
    )
    return rows, notes, extended, exhausted


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, help="Opt in to paid calls, with a resumable run directory")
    p.add_argument("--out", type=Path, default=ARCHIVE, help="Destination .json.gz archive")
    p.add_argument("--model", choices=MODELS, default=MODELS[0])
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--max-per-role", type=int, default=16)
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
    if not api.get_api_key("axonhub") and SECRET_PATH.is_file():
        os.environ["AXONHUB_API_KEY"] = SECRET_PATH.read_text().strip()
    if not api.get_api_key("axonhub"):
        raise SystemExit("AXONHUB_API_KEY missing. No requests sent.")
    os.environ.setdefault("REVIEW_TIMEOUT", "180")
    collect(
        args.collect,
        {args.model: dict(pricing=RATES)},
        args.workers,
        args.cost_stop,
        protocol=plan,
        job_graph=lambda: jobs,
        seed=SEED,
        max_per_role=args.max_per_role,
    )
    data = pack(args.collect, len(jobs))
    merge(obs, extended, data)
    write_archive(args.out, data)
    print(f"Wrote verified archive to {args.out}")


if __name__ == "__main__":
    main()
