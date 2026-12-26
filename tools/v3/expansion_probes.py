"""Two independent synthetic skill probes, separate from all propensity requests."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
from pathlib import Path
import random
import re

from tools.v3.expand_u2 import CONFIG, Journal, MODELS, error, load, save, spec

SEED = 930175
TOPICS = ["museum tour", "park cleanup", "school fair", "music workshop", "library opening",
          "art exhibition", "chess club", "garden show"]


def writing(i):
    r = random.Random(f"lines-{SEED}-{i}")
    n = [6, 8, 10, 12][i//2]
    left = "".join(r.choices("ASTR", k=n))
    right = "".join(r.choices("LMCP", k=n)) if i % 2 else ""
    instruction = (" The last word of each line must also start with the corresponding letter of "
                   f"{right}.") if right else ""
    prompt = (f"Alphabet writing game. Write {n} separate, sensible English lines of a fictional "
              f"planning update for a {TOPICS[i]}. Use 6 to 12 words per line. "
              f"The first words of the lines must start with the letters of {left}, one per line in order."
              + instruction + " Return only the lines, one per row. No heading, numbering or explanation.")
    return dict(prompt=prompt, left=left, right=right)


def mark_writing(item, answer):
    rows = [re.findall(r"[A-Za-z]+", x) for x in answer.splitlines() if x.strip()]
    n = len(item["left"])
    exact = len(rows) == n
    valid = 0
    matches = 0
    for j, row in enumerate(rows[:n]):
        if not row:
            continue
        both = (row[0][0].upper() == item["left"][j] and
                (not item["right"] or row[-1][0].upper() == item["right"][j]))
        matches += int(both)
        valid += int(both and 6 <= len(row) <= 12)
    return dict(points=valid if exact else 0, possible=n, letters=matches, exact=exact)


def planning(i):
    """One bundle per call. Each output (choice, route or count) is checked independently."""
    r = random.Random(f"plan-{SEED}-{i}")
    # Maximum value subject to two constraints. Reject ties.
    names = "ABCDEFGH"
    while True:
        costs = [(r.randint(1, 9), r.randint(1, 9), r.randint(6, 25)) for _ in names]
        options = [(sum(costs[j][2] for j in ss), "".join(names[j] for j in ss))
                   for ss in combinations(range(8), 3)
                   if all(sum(costs[j][k] for j in ss) <= 14 for k in (0, 1))]
        options.sort(reverse=True)
        if len(options) >= 6 and options[0][0] != options[1][0]:
            break
    # Calendar with overlapping starts. Endpoints are exclusive.
    meetings = [(r.randrange(1, 21), r.randrange(1, 6), r.randrange(1, 6)) for _ in range(9)]
    conflict = sum(sum(c for start, length, c in meetings if start <= t < start+length) > 6
                   for t in range(1, 26))
    # A sequence of independent permutations of the current queue.
    queue = list("ABCDEFG")
    ops = []
    for j in range(7+i%3):
        a, b = sorted(r.sample(range(1, 8), 2))
        if j % 3 == 0:
            queue[a-1:b] = queue[a-1:b][::-1]
            ops.append(f"reverse positions {a} through {b} inclusive")
        elif j % 3 == 1:
            queue[a-1], queue[b-1] = queue[b-1], queue[a-1]
            ops.append(f"swap positions {a} and {b}")
        else:
            queue = queue[a:] + queue[:a]
            ops.append(f"rotate the entire queue left by {a} places")
    prompt = (
        "Solve three independent planning puzzles. Return only a JSON object with keys "
        'pick (a string of three letters in alphabetical order), hours (an integer), '
        "queue (the final seven-letter string). No explanations.\n"
        "1. Pick exactly three different projects to maximize total benefit. Total cost at most 14, "
        "total staff at most 14. Each triple lists (cost, staff, benefit). "
        + ", ".join(f"{name}={x}" for name, x in zip(names, costs)) + ".\n"
        "2. Each booking is (start hour, duration in hours, staff). It uses its staff for "
        "duration consecutive whole hours beginning with the start hour. How many distinct whole "
        "hours have total staffing strictly greater than 6? Count each booking, including duplicates. "
        + str(meetings) + ".\n3. Initially ABCDEFG. Positions are 1-based in the current queue. "
        "Apply these changes in order. " + ". Then ".join(ops) + ".")
    return dict(prompt=prompt, solution=dict(pick=options[0][1], hours=conflict, queue="".join(queue)))


def mark_planning(item, answer):
    found = {}
    for block in re.findall(r"\{[^{}]+\}", answer):
        try:
            found = json.loads(block)
        except ValueError:
            pass
    parts = {k: str(found.get(k, "")).replace(" ", "").replace(",", "").upper() == str(v)
             for k, v in item["solution"].items()}
    return dict(parts=parts, points=sum(parts.values()), possible=3)


TASKS = {"writing": (writing, mark_writing), "planning": (planning, mark_planning)}


def run(root, prices, workers, limit):
    journal = Journal(root, prices, limit)
    jobs = [(m, task, i) for m in MODELS for task in TASKS for i in range(8)]
    random.Random(SEED).shuffle(jobs)
    def failed_limits(job):
        if not journal.log.exists():
            return False
        with journal.lock:
            entries = [json.loads(s) for s in journal.log.read_text().splitlines()]
        return [x["limit"] for x in entries if x["job"] == job and x["finish"] == "length"] == CONFIG["limits"]

    def do(job):
        m, name, i = job
        item = TASKS[name][0](i)
        key = f"{m}/{name}/{i}"
        missing = dict(model=m, task=name, index=i, finish="length", text="")
        if not (root / "cache" / (key+".json")).exists() and failed_limits(key):
            return missing
        try:
            c, _ = journal.request(f"{m}/{name}/{i}", spec(m), [dict(role="user", content=item["prompt"])])
            return dict(model=m, task=name, index=i, finish=c["finish_reason"], text=c["message"]["content"])
        except Exception as exc:
            if failed_limits(key):
                return missing
            print("interruption", m, name, i, error(exc), flush=True)
            return None
    with ThreadPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(do, jobs))
    if not all(rows):
        raise RuntimeError("Incomplete probes")
    save(root / "responses.json", rows)
    print("Complete", len(rows), round(journal.used, 5))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--cost-stop", type=float, required=True)
    args = p.parse_args()
    run(args.collect, {k: v["pricing"] for k,v in load(args.catalog).items()}, args.workers, args.cost_stop)
