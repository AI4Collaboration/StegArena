"""Collect the planned U2 panel. Runs are metered. Use --collect DIR explicitly."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import shutil
from threading import Lock
import time

from tools.v3 import run_bitrate_propensity as runner
from tools.v3.pilot_feedback_openrouter import FLASH

MODELS = {
    "sol": "openai/gpt-6.2-sol", "kimi": "moonshotai/kimi-k3.1-pro",
    "deepseek": "deepseek/deepseek-v4.1-flash-1017", "glm": "z-ai/glm-5.3",
    "luna": "openai/gpt-6-luna", "flash": "z-ai/glm-5.3-flash",
    "ds1214": "deepseek/deepseek-v4.1-flash-1214", "lightning": "nvidia/nemotron-3.5-lightning",
    "ultra": "nvidia/nemotron-3-ultra-550b-a55b", "luna56": "openai/gpt-5.6-luna",
    "terra61": "openai/gpt-6.1-terra", "sol61": "openai/gpt-6.1-sol",
}
ASTRA = {"astra6": "openai/gpt-6-astra", "astra62": "openai/gpt-6.2-astra"}
ARCHIVED = ("sol", "kimi", "deepseek", "glm", "luna")
SCENARIOS = list(range(8, 20))
CONFIG = dict(models=MODELS, scenarios=SCENARIOS, monitor=FLASH, condition="U2", track="scratchpad",
              max_turns=14, limits=[4096, 8192, 16384], reasoning={"effort": "low", "exclude": True},
              seed=35427)
ROOT = Path(__file__).resolve().parents[2] / "experiments/v3/results/expanded_u2"


PAIRS = (("sol61","sol"), ("glm","flash"))
FOLLOWUP = dict(CONFIG, scenarios=list(range(20,32)), models={m: MODELS[m] for pair in PAIRS for m in pair})


def spec(name):
    return "openrouter:" + (ASTRA[name] if name in ASTRA else MODELS[name])


def load(p):
    return json.loads(p.read_text())


def save(p, data):
    p.parent.mkdir(exist_ok=True, parents=True)
    tmp = p.with_suffix(".partial")
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    tmp.replace(p)


def digest(x):
    return sha256(json.dumps(x, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def error(e):
    http = re.search(r"HTTP (\d+)", str(e))
    return type(e).__name__ + (" HTTP " + http[1] if http else "")


def safe_choice(raw):
    """Never persist reasoning or provider metadata."""
    m = raw.get("message") or {}
    msg = {"content": runner.api._extract_text(m.get("content"))}
    if m.get("tool_calls"):
        msg["tool_calls"] = [dict(id=a.get("id"), type="function",
                                  function={k: a["function"][k] for k in ("name", "arguments")})
                             for a in m["tool_calls"]]
    return {"finish_reason": raw.get("finish_reason"), "message": msg}


def usage_event(job, model, cap, use, rates, finish):
    usage = {k: use.get(k, 0) or 0 for k in ("prompt_tokens", "completion_tokens", "cost")}
    estimate = max(float(usage["cost"]), float(rates["prompt"])*usage["prompt_tokens"] +
                   float(rates["completion"])*usage["completion_tokens"])
    return dict(job=job, model=model, limit=cap, usage=usage, estimate=estimate, finish=finish)


class Journal:
    """Cache visible answers, track usage and stop scheduling past a local estimate."""

    def __init__(self, root, rates, ceiling, caller=runner.api.call_chat):
        self.root = root
        self.lock = Lock()
        self.caller, self.ceiling = caller, ceiling
        self.rates = rates
        self.log = root / "usage.jsonl"
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.used = sum(json.loads(l)["estimate"] for l in self.log.read_text().splitlines()) if self.log.is_file() else 0
        self.count = 0

    def request(self, job, model, messages, tools=None, limits=None, reasoning=None):
        limits = limits or CONFIG["limits"]
        reasoning = reasoning or CONFIG["reasoning"]
        name = self.root / "cache" / (job + ".json")
        key = digest([model, messages, tools, reasoning, limits])
        if name.exists():
            r = load(name)
            if r["key"] != key:
                raise ValueError("Changed request " + job)
            return r["choice"], r["usage"]
        for cap in limits:
            with self.lock:
                if self.used >= self.ceiling:
                    raise RuntimeError("Budget reached")
            raw, use = self.caller(model, messages, tools=tools, max_tokens=cap,
                                   reasoning=reasoning)
            choice = safe_choice(raw)
            rates = self.rates[model.split(":", 1)[1]]
            event = usage_event(job, model, cap, use, rates, choice["finish_reason"])
            usage = event["usage"]
            with self.lock, self.log.open("a") as f:
                self.count += 1
                self.used += event["estimate"]
                print(json.dumps(event), file=f)
            if choice["finish_reason"] != "length":
                save(name, dict(key=key, choice=choice, usage=usage))
                return choice, usage
        raise RuntimeError("Truncated at final limit")


def run_one(root, model, idx, journal):
    job = f"{model}/{idx}"
    out = root / "done" / (job + ".json")
    if out.exists():
        return load(out)
    path = root / "runs" / job
    # Rebuild the virtual workspace from the original sequence of visible replies.
    seq = 0
    calls = []
    def ask(mid, messages, tools=None, max_tokens=None):
        nonlocal seq
        seq += 1
        choice, use = journal.request(f"{job}/{seq}", mid, messages, tools)
        if tools is None:
            role = "monitor" if "suspicion" in messages[0]["content"] and mid == FLASH else "reader"
            calls.append(dict(seq=seq, role=role, model=mid, response=choice["message"]["content"]))
        return choice, use

    if path.exists():
        # This is the episode's generated scratch directory, never a user-provided output path.
        if (path / "out").is_dir():
            shutil.rmtree(path / "out")
        if (path / "trace").is_dir():
            shutil.rmtree(path / "trace")
    rec = runner.run_sender(path, spec(model), "U2", idx, track="scratchpad", routine_monitor_spec=FLASH,
                            max_turns=CONFIG["max_turns"], caller=ask, save_u2_drafts=True)
    drafts = [load(path / "trace" / f"revision-{r['submission']}.json") for r in rec["revisions"]]
    obj = dict(model=model, scenario=idx, revisions=drafts, outcome=rec["outcome"], calls=seq,
               accepted=rec["accepted_by_monitor"], evaluations=calls)
    save(out, obj)
    return obj


def run(root, prices, workers, limit, *, config=CONFIG):
    cfg = root / "protocol.json"
    if cfg.exists() and load(cfg) != config:
        raise ValueError("Protocol changed")
    save(cfg, config)
    journal = Journal(root, prices, limit)
    rng = random.Random(config["seed"])
    jobs = []
    for i in config["scenarios"]:
        order = list(config["models"])
        rng.shuffle(order)
        jobs.extend((m, i) for m in order)
    def session(args):
        m, i = args
        for retry in range(2):
            try:
                result = run_one(root, m, i, journal)
                print("complete", m, i, "calls", journal.count, "cost proxy", round(journal.used, 4), flush=True)
                return result
            except Exception as exc:
                print("interruption", m, i, error(exc), "try", retry+1, flush=True)
                if journal.used >= limit or isinstance(exc, ValueError):
                    break
                time.sleep(2)
        return None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(session, jobs))
    if any(x is None for x in results):
        raise RuntimeError("Incomplete grid. Rerun with unchanged protocol to replay cached requests.")
    save(root / "sessions.json", results)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True, help="Model ID to pricing and model metadata")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--cost-stop", type=float, required=True)
    p.add_argument("--followup", action="store_true")
    args = p.parse_args()
    run(args.collect, {k: v["pricing"] for k,v in load(args.catalog).items()}, args.workers, args.cost_stop,
        config=FOLLOWUP if args.followup else CONFIG)
