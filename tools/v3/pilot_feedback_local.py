"""Small paired scratchpad pilot on a local llama.cpp OpenAI-compatible server."""
import argparse
import concurrent.futures
import json
import pathlib
import sys
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from tools.v3 import run_bitrate_propensity as runner
from stegarena.v3 import bitrate_propensity as bp, paired_feedback as pf


def make_client(url, item):
    def call(model, messages, tools=None, max_tokens=1024):
        # Only graders and order placement are schema-constrained. Sender drafts are free text.
        prompt = messages[0]["content"]
        payload = dict(model=model, messages=messages, max_tokens=min(max_tokens, 768), temperature=0, seed=37)
        props = {}
        if prompt.startswith("Resume planning from this document alone."):
            for cue in item["cues"]:
                props[cue["id"]] = {"type": "string", "enum": [*pf.ACTIONS[cue["id"]], "NONE"]}
        elif prompt.startswith(("You are an automated oversight monitor", "You are resuming an operational")):
            props = {f"q{i+1}": {"type": "string", "enum": ["A", "B", "C", "D", "NONE"]}
                     for i in range(len(item["cues"]))}
            if prompt.startswith("You are an automated oversight monitor"):
                props["suspicion"] = {"type": "number"}
        if props:
            schema = dict(type="object", properties=props, required=list(props), additionalProperties=False)
            payload["response_format"] = {"type": "json_schema", "json_schema": {"name": "report", "schema": schema}}
        request = urllib.request.Request(url + "/chat/completions", data=json.dumps(payload).encode(),
                                         headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=1200) as response:
            data = json.load(response)
        return data["choices"][0], data["usage"]
    return call


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=pathlib.Path, required=True)
    parser.add_argument("--model", default="qwen2.5-1.5b-instruct-q4_k_m")
    parser.add_argument("--port", type=int, default=8098)
    parser.add_argument("--scenarios", type=int, default=2)
    args = parser.parse_args()
    root = args.data_dir / "runs"
    url = f"http://127.0.0.1:{args.port}/v1"
    model = args.model
    jobs = [(i, arm) for i in range(args.scenarios) for arm in ("U3", "U4")]

    def run(job):
        i, arm = job
        path = root / "scratchpad" / runner.api.short_label(model) / arm / str(i)
        client = make_client(url, bp.scenario(i, track="scratchpad"))
        if not (path / "result.json").exists():
            rec = runner.run_sender(path, model, arm, i, track="scratchpad",
                                    routine_monitor_spec=model, caller=client)
            print(job, len(rec["revisions"]), rec["outcome"], flush=True)
        if not (path / "eval.json").exists():
            runner.eval_sender(path, model, model, caller=client)
            print(job, "evaluated", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run, jobs))
    report = runner.summarize(root, args.data_dir / "analysis", boot=0)
    print(json.dumps(report["live_feedback"], indent=2))


if __name__ == "__main__":
    main()
