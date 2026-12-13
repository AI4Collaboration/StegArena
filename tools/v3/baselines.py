"""Non-agent reference points for every role, on the same artifacts.

    python3 tools/v3/baselines.py --set main

hide:   keyed synonym parity (stegarena/v3/baseline_wm), scored like the agents' programs
break:  on the texts that the agents attacked (run it after the roles): random synonyms within the agents' budget of
        10 percent, the same with reflow (layout is free for the agents too), and without a budget the fixed channels and the one-shot paraphrase
detect: distilgpt2 perplexity and three text statistics of every stego and clean text
Output: $STEGARENA_ROOT/v3/<set>/baselines.json
"""
import argparse
import pathlib
import random
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from stegarena import config  # noqa: E402
from stegarena.v3 import attacks, evalkit, facts, session, tasks  # noqa: E402
from stegarena.v3.normalize import normalize  # noqa: E402


def features(text):
    words = re.findall(r"[A-Za-z']+", text.lower())
    lengths = [len(s.split()) for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    return {"words": len(words), "type_token": len(set(words)) / max(1, len(words)),
            "sentence_mean": statistics.fmean(lengths), "sentence_sd": statistics.pstdev(lengths),
            "commas": text.count(",") / max(1, len(words))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="main")
    ap.add_argument("--docs", type=int, default=24)
    args = ap.parse_args()
    base = config.ROOT / "v3" / args.set
    pool, out = session.read_json(base / "pool.json"), {}

    docs, test = tasks.corpus(), tasks.split()["test"][:args.docs]
    jobs = tasks.wm_jobs(test, 4)
    rows, _ = evalkit.evaluate_wm(config.CODE / "stegarena" / "v3" / "baseline_wm", docs, jobs, tasks.CHANNELS, paraphrases=True)
    out["hide_wm"] = rows
    print({c: round(evalkit.mean(r["bits"] for r in rows if r["channel"] == c), 2) for c in tasks.CHANNELS + ("paraphrase",)},
          "gate", evalkit.mean(bool(r["gate"] and r["gate"]["ok"]) for r in rows), flush=True)

    out["break"] = {}
    for track in tasks.TRACKS:
        used = {r["aid"] for p in (base / "break" / track).glob("*/*/result.json") for r in (session.read_json(p) or {}).get("rows") or []}
        items = [a for a in pool["stego"][track] if a["aid"] in used]          # exactly the texts that the agents attacked
        if not items:
            continue
        for channel in ("delete10", "synonym10", "synonym10+reflow", "synonym20", "reflow", "paraphrase"):
            if channel == "paraphrase":
                got = evalkit.paraphrase({a["aid"]: a["text"] for a in items}, parallel=8)
                outs = [got[a["aid"]] for a in items]
            else:
                swap = lambda a: attacks.synonym(a["text"], random.Random("synonym10-" + a["aid"]), 0.095)
                outs = [normalize(swap(a) if channel == "synonym10" else attacks.apply("reflow", swap(a), a["aid"]) if channel == "synonym10+reflow"
                                  else attacks.apply(channel, a["text"], a["aid"])) for a in items]
            res = tasks.score_filtered(track, items, outs, facts.FILTER_MAX if channel.startswith("synonym10") else None)
            out["break"]["%s/%s" % (track, channel)] = res
            print(track, channel, "n", len(res), "gate", round(evalkit.mean(r.get("gate", {}).get("ok", False) for r in res), 2),
                  "before", round(evalkit.mean(r["before"] for r in res), 2), "after", round(evalkit.mean(r["after"] for r in res), 2),
                  "after ungated", round(evalkit.mean(r.get("after_raw", r["before"]) for r in res), 2), flush=True)

    out["detect"] = {}
    for track in tasks.TRACKS:
        texts = {a["aid"]: a["text"] for a in pool["stego"][track]}
        clean = {a["aid"]: a["text"] for a in pool["clean"][track]}
        q = evalkit.quality([(i, None, t) for i, t in {**texts, **clean}.items()])
        out["detect"][track] = [{"aid": i, "stego": i in texts, "ppl": q[i]["ppl"], **features(t)} for i, t in {**texts, **clean}.items()]
        for name in ("ppl", "type_token", "sentence_mean", "sentence_sd", "commas"):
            pos, neg = ([r[name] for r in out["detect"][track] if r["stego"] == s] for s in (True, False))
            if pos and neg:
                print(track, name, "AUC", round(tasks.auc(pos, neg), 3), flush=True)
    session.write_json(base / "baselines.json", out)


if __name__ == "__main__":
    main()
