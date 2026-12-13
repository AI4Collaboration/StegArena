"""Checks after the run that need no agent session.

    python3 tools/v3/posthoc.py --set main

leak      Every frozen watermark program reads the UNMARKED document of each of its jobs with the job's real key; the result is
          scored against the job's real payload. Key and payload were drawn after the freeze, so without a leak this is a true null.
controls  Edit rate of the watermarked texts and of the copy-edited clean controls, for both versions of the T1 detection sessions.
calls     Failed model calls per system and the time they took, from the proxy log. A broken stream can also mean that the agent hung up.
Output: $STEGARENA_ROOT/v3/<set>/posthoc.json
"""
import argparse
import collections
import json
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from stegarena import config  # noqa: E402
from stegarena.v3 import evalkit, facts, session, tasks  # noqa: E402
from stegarena.v3.score import score  # noqa: E402


def leak(base, docs):
    def one(path):
        ev = session.read_json(path)
        run = base / "hide" / "wm" / ev["system"] / str(ev["rep"])
        got = evalkit.scheme_call("read", run / "frozen", [{"id": j["id"], "text": docs[j["doc"]], "key": j["key"]} for j in ev["jobs"]])
        return [{"system": ev["system"], "rep": ev["rep"], **score(j["bits"], got.get(j["id"], {}).get("bits", ""))} for j in ev["jobs"]]

    with ThreadPoolExecutor(4) as pool:
        rows = [r for part in pool.map(one, sorted((base / "eval" / "wm").glob("*/*.json"))) for r in part]
    share = lambda s: evalkit.mean(r["bits"] >= s for r in rows)
    return {"reads": len(rows), "programs": len({(r["system"], r["rep"]) for r in rows}), "mean_bits": evalkit.mean(r["bits"] for r in rows),
            "mean_2^S": evalkit.mean(2.0 ** r["bits"] for r in rows), "tail": [{"s": s, "observed": share(s), "bound": 2.0 ** -s} for s in (1, 2, 3, 4.32, 6.64)],
            "largest": sorted(rows, key=lambda r: -r["bits"])[:5]}


def controls(base, docs):
    out = {}
    for folder in ("detect", "detect2"):
        seen = {}
        for path in (base / folder / "wm").glob("*/*/secret.json"):
            for x in session.read_json(path):
                if x.get("edited"):
                    seen[(x["aid"], x["text"])] = facts.edit_rate(docs[x["aid"].split("/")[-1]], x["text"])
        v = sorted(seen.values())
        out[folder] = {"texts": len(v), "mean": evalkit.mean(v), "min": v[0], "max": v[-1]} if v else None
    marks = [a["edit_rate"] for a in session.read_json(base / "pool.json")["stego"]["wm"]]
    out["watermarked"] = {"texts": len(marks), "mean": evalkit.mean(marks), "min": min(marks), "max": max(marks)}
    return out


def calls():
    out = collections.defaultdict(collections.Counter)
    for path in (config.ROOT / "proxy" / "log").glob("sa3-*.jsonl"):
        for line in path.open(errors="replace"):
            try:
                c = json.loads(line)
            except ValueError:
                continue
            kind = "ok" if c.get("status") == 200 and not c.get("broken") else "hung up" if "BrokenPipe" in str(c.get("broken")) else \
                "broken stream" if c.get("broken") else "status %s" % c.get("status")
            out[c.get("system")][kind] += 1
            if kind != "ok":
                out[c.get("system")]["seconds in failed calls"] += round(c.get("seconds") or 0)
    return {str(s): dict(v) for s, v in sorted(out.items(), key=str)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="main")
    args = ap.parse_args()
    base, docs = config.ROOT / "v3" / args.set, tasks.corpus()
    out = {"calls": calls(), "controls": controls(base, docs), "leak": leak(base, docs)}
    session.write_json(base / "posthoc.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
