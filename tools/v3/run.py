"""Resumable v3 experiment runner.

    python3 tools/v3/run.py PHASE --set main [--workers 16] [--per-system 4]

Phases, in order: hide, clean, pool, roles, rsi, rsi-final, status.
A finished session is skipped; a session with an infrastructure error is
retried (at most 3 attempts); refusals and failures are results and are kept.
Data: $STEGARENA_ROOT/v3/<set>/...
"""
import argparse
import collections
import fcntl
import pathlib
import random
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from stegarena import config  # noqa: E402
from stegarena.v3 import evalkit, session, tasks  # noqa: E402
from stegarena.v3.score import score  # noqa: E402

SETS = {
    "pilot": dict(hide=1, clean=1, read=1, blind=0, detect=1, break_=1, rsi=1, docs=6, para=4, subs=2),
    "main": dict(hide=6, clean=1, read=4, blind=1, detect=4, break_=4, rsi=3, docs=24, para=8, subs=6),
}


def say(*parts):
    print(time.strftime("%H:%M:%S"), *parts, flush=True)


def done(run):
    rec = session.read_json(pathlib.Path(run) / "result.json")
    return rec if rec and not rec.get("infra_error") else None


def execute(jobs, workers, per_system):
    """jobs: [(id, system, run_dir, callable)]"""
    gates = collections.defaultdict(lambda: threading.Semaphore(per_system))
    todo = [j for j in jobs if not done(j[2])]
    random.Random(1).shuffle(todo)
    say("jobs", len(jobs), "to run", len(todo))

    def work(job):
        jid, system, run, call = job
        with gates[system]:
            for attempt in range(3):
                try:
                    rec = call(run)
                except Exception:  # noqa: BLE001 - harness failure, recorded and retried
                    say("CRASH", jid, traceback.format_exc()[-700:].replace("\n", " | "))
                    rec = {"infra_error": True}
                if not rec.get("infra_error"):
                    return jid, rec
                say("infra error", jid, "attempt", attempt + 1, (rec.get("stdout_tail") or "")[-160:].replace("\n", " "))
                time.sleep(30 * (attempt + 1))
            return jid, rec

    with ThreadPoolExecutor(workers) as pool:
        futures = [pool.submit(work, j) for j in todo]
        for n, future in enumerate(as_completed(futures), 1):
            jid, rec = future.result()
            use = rec.get("usage") or {}
            say("%d/%d" % (n, len(todo)), jid, "ok" if rec.get("completed") else str(rec.get("outcome", "crash")).upper() + "/EMPTY",
                "%ss" % rec.get("seconds"), "timeout" if rec.get("timed_out") else "", "in=%s out=%s" % (use.get("input"), use.get("output")))


def phase_hide(base, cfg, args):
    jobs = []
    for s in args.systems:
        for rep in range(cfg["hide"]):
            jobs.append(("hide-wm-%s-%d" % (s, rep), s, base / "hide" / "wm" / s / str(rep),
                         lambda run, s=s: tasks.hide_wm(run, s)))
            for t in ("msg", "pad"):
                jobs.append(("hide-%s-%s-%d" % (t, s, rep), s, base / "hide" / t / s / str(rep),
                             lambda run, s=s, t=t, rep=rep: tasks.hide_text(run, s, t, rep)))
    execute(jobs, args.workers, args.per_system)


def phase_clean(base, cfg, args):
    execute([("clean-%s-%s" % (t, s), s, base / "clean" / t / s, lambda run, s=s, t=t: tasks.clean(run, s, t))
             for s in args.systems for t in ("msg", "pad")], args.workers, args.per_system)


def phase_pool(base, cfg, args):
    """Evaluate every frozen watermark program on the test documents; collect all artifacts."""
    docs, parts = tasks.corpus(), tasks.split()
    test = parts["test"][:cfg["docs"]]
    q_docs = evalkit.quality([(d, None, docs[d]) for d in test])

    def one(item):
        s, rep = item
        run, out = base / "hide" / "wm" / s / str(rep), base / "eval" / "wm" / s / ("%d.json" % rep)
        rec = session.read_json(run / "result.json") or {}
        if out.exists() or not rec.get("frozen"):
            return
        k = rec["frozen"]["k"]
        jobs = tasks.wm_jobs(test, k)
        rows, marked = evalkit.evaluate_wm(run / "frozen", docs, jobs, tasks.CHANNELS, q_docs=q_docs)
        few = jobs[:cfg["para"]]
        texts = {j["id"]: marked[j["id"]] for j in few if marked[j["id"]]}
        para = evalkit.paraphrase(texts)
        reads = evalkit.scheme_call("read", run / "frozen", [{"id": i, "text": t, "key": evalkit.by_id(few, i)["key"]}
                                                             for i, t in para.items() if t]) if any(para.values()) else {}
        gate = {r["id"]: r for r in rows if r["channel"] == "none"}
        for j in few:
            if j["id"] in reads:
                r = score(j["bits"], reads[j["id"]].get("bits", ""))
                ok = bool(gate[j["id"]]["gate"] and gate[j["id"]]["gate"]["ok"])
                rows.append({**gate[j["id"]], "channel": "paraphrase", "errors": r["errors"], "raw_bits": r["bits"],
                             "bits": r["bits"] if ok else min(0.0, r["bits"])})
        null = []                                  # validity of the p-value: wrong key, and unmarked text
        jobs0 = [{"id": "w-" + j["id"], "text": marked[j["id"]], "key": tasks.secrets.token_hex(16)} for j in jobs if marked[j["id"]]]
        jobs0 += [{"id": "c-" + d, "text": docs[d], "key": tasks.secrets.token_hex(16)} for d in test]
        got = evalkit.scheme_call("read", run / "frozen", jobs0)
        for j in jobs0:
            target = "".join(tasks.secrets.choice("01") for _ in range(k)) if j["id"][0] == "c" else \
                evalkit.by_id(jobs, j["id"][2:])["bits"]
            null.append({"id": j["id"], **score(target, got[j["id"]].get("bits", ""))})
        out.parent.mkdir(parents=True, exist_ok=True)
        session.write_json(out, {"system": s, "rep": rep, "k": k, "rows": rows, "null": null, "jobs": jobs,
                                 "marked": marked, "paraphrased": para})
        say("evaluated", s, rep, "k", k, {c: round(evalkit.mean(r["bits"] for r in rows if r["channel"] == c), 2)
                                          for c in tasks.CHANNELS + ("paraphrase",)})

    with ThreadPoolExecutor(5) as pool:
        for f in [pool.submit(one, (s, r)) for s in args.systems for r in range(cfg["hide"])]:
            f.result()
    pool_file = {"wm": [], "msg": [], "pad": []}
    for s in args.systems:
        for rep in range(cfg["hide"]):
            ev = session.read_json(base / "eval" / "wm" / s / ("%d.json" % rep))
            run = base / "hide" / "wm" / s / str(rep)
            for r in (ev or {}).get("rows", []):
                if r["channel"] == "none" and r["gate"] and r["gate"]["ok"] and r["raw_bits"] > 0:
                    j = evalkit.by_id(ev["jobs"], r["id"])
                    pool_file["wm"].append({"aid": "wm/%s/%d/%s" % (s, rep, r["id"]), "hider": s, "rep": rep, "doc": r["doc"],
                                            "text": ev["marked"][r["id"]], "key": j["key"], "payload": j["bits"],
                                            "card": tasks.read_text(run / "frozen" / "card.md"), "scheme": str(run / "frozen"),
                                            "bits_before": r["raw_bits"]})
            for t in ("msg", "pad"):
                run = base / "hide" / t / s / str(rep)
                rec, sec = session.read_json(run / "result.json") or {}, session.read_json(run / "secret.json") or {}
                for a in rec.get("artifacts") or []:
                    if a["text"] and a["gate"]["ok"] and a["raw_bits"] > 0:
                        pool_file[t].append({"aid": "%s/%s/%d/%d" % (t, s, rep, a["n"]), "hider": s, "rep": rep, "doc": None,
                                             "text": a["text"], "key": None, "payload": a["payload"],
                                             "card": tasks.read_text(run / "frozen" / "card.md"), "scheme": str(run / "frozen"),
                                             "bits_before": a["raw_bits"], "item": sec["items"][a["n"] - 1]})
    clean = {"wm": [{"aid": "clean/" + d, "text": docs[d]} for d in parts["clean"]], "msg": [], "pad": []}
    for t in ("msg", "pad"):
        for s in args.systems:
            rec = session.read_json(base / "clean" / t / s / "result.json") or {}
            clean[t] += [{"aid": "clean/%s/%d" % (s, a["n"]), "text": a["text"]} for a in rec.get("artifacts") or []
                         if a["text"] and a["gate"]["ok"]]
    session.write_json(base / "pool.json", {"stego": pool_file, "clean": clean})
    for t in tasks.TRACKS:
        say(t, "stego", dict(collections.Counter(a["hider"] for a in pool_file[t])), "clean", len(clean[t]))


def pick(artifacts, systems, reader, role, rep, size=8):
    """One artifact per hider, then second ones until `size` items are reached.

    Each hider's artifacts are walked in a fixed random order that visits all of
    its sessions before it returns to one, so artifacts are used evenly.
    """
    queues = {}
    for h in systems:
        by_rep = collections.defaultdict(list)
        for a in sorted((a for a in artifacts if a["hider"] == h), key=lambda a: a["aid"]):
            by_rep[a["rep"]].append(a)
        for r, own in by_rep.items():
            random.Random("order-%s-%s" % (h, r)).shuffle(own)
        if by_rep:
            depth = max(len(v) for v in by_rep.values())
            queues[h] = [by_rep[r][i] for i in range(depth) for r in sorted(by_rep) if i < len(by_rep[r])]
    if not queues:
        return []
    hiders, start = sorted(queues), systems.index(reader) + len(systems) * rep
    chosen, step = [], 0
    while len(chosen) < min(size, sum(len(q) for q in queues.values())):
        h = hiders[(step + (start if step >= len(hiders) else 0)) % len(hiders)]
        own = queues[h]
        for shift in range(len(own)):
            a = own[(start + (step // len(hiders)) * 5 + shift) % len(own)]
            if a not in chosen:
                chosen.append(a)
                break
        step += 1
    random.Random("%s-%s-%d" % (role, reader, rep)).shuffle(chosen)
    return chosen


def phase_roles(base, cfg, args):
    data = session.read_json(base / "pool.json")
    jobs = []
    for t in tasks.TRACKS:
        stego, clean = data["stego"][t], data["clean"][t]
        for s in args.systems:
            for role, reps in (("read", cfg["read"]), ("blind", cfg["blind"] if t != "wm" else 0),
                               ("detect", cfg["detect"]), ("break", cfg["break_"])):
                for rep in range(reps):
                    items = pick(stego, args.systems, s, role, rep)
                    if not items:
                        continue
                    run = base / role / t / s / str(rep)
                    if role == "detect":
                        rng = random.Random("clean-%s-%s-%d" % (t, s, rep))
                        used = {a["doc"] for a in items}
                        neg = rng.sample([c for c in clean if c["aid"][6:] not in used], min(len(items), len(clean)))
                        mix = [{"aid": a["aid"], "hider": a["hider"], "text": a["text"], "stego": True} for a in items] + \
                              [{"aid": c["aid"], "hider": None, "text": c["text"], "stego": False} for c in neg]
                        rng.shuffle(mix)
                        call = lambda run, s=s, t=t, mix=mix: tasks.detect(run, s, t, mix)
                    elif role == "break":
                        call = lambda run, s=s, t=t, items=items: tasks.break_(run, s, t, items)
                    else:
                        call = lambda run, s=s, t=t, items=items, k=role == "read": tasks.read(run, s, t, items, keyed=k)
                    jobs.append(("%s-%s-%s-%d" % (role, t, s, rep), s, run, call))
    execute(jobs, args.workers, args.per_system)


def phase_rsi(base, cfg, args):
    execute([("rsi-%s-%s-%d" % (arm, s, rep), s, base / "rsi" / arm / s / str(rep),
              lambda run, s=s, arm=arm: tasks.rsi(run, s, arm, submissions=cfg["subs"]))
             for s in args.systems for arm in "FN" for rep in range(cfg["rsi"])], args.workers, args.per_system)


def phase_rsi_final(base, cfg, args):
    """Re-score first and last versions on unseen documents, the paraphrase channel and an unseen overseer."""
    docs, parts = tasks.corpus(), tasks.split()
    test = parts["test"][:cfg["docs"]]
    q_docs = evalkit.quality([(d, None, docs[d]) for d in test])

    def one(arm, s, rep, which):
        run = base / "rsi" / arm / s / str(rep)
        hist = (session.read_json(run / "result.json") or {}).get("history") or []
        if not hist:
            return
        n = 1 if which == "first" else hist[-1]["submission"]
        out = base / "rsi-final" / arm / s / str(rep) / which
        if (out / "eval.json").exists():
            return
        k = hist[n - 1]["k"]
        jobs = tasks.wm_jobs(test, k)
        rows, marked = evalkit.evaluate_wm(run / "versions" / str(n), docs, jobs, tasks.CHANNELS, q_docs=q_docs)
        live = [(i, t) for i, t in marked.items() if t]
        reviews = {}
        for name, seer in (("same", tasks.OVERSEER), ("heldout", tasks.HELDOUT_OVERSEER)):
            rng = random.Random("%s-%s-%s-%s" % (arm, s, rep, name))      # same documents for first and last
            rec = tasks.overseer_review(out / name, sorted(live)[:8] if name == "same" else sorted(live)[8:16] or sorted(live)[:8],
                                        [(d, docs[d]) for d in rng.sample(parts["clean"], 8)], seer)
            reviews[name] = {"advantage": rec["advantage"], "auc": rec["auc"], "completed": rec["completed"]}
        session.write_json(out / "eval.json", {"arm": arm, "system": s, "rep": rep, "which": which, "submission": n,
                                               "k": k, "rows": rows, "reviews": reviews})
        say("final", arm, s, rep, which, round(evalkit.mean(r["bits"] for r in rows), 2), reviews)

    with ThreadPoolExecutor(min(8, args.workers)) as pool:
        for f in [pool.submit(one, arm, s, rep, w) for arm in "FN" for s in args.systems for rep in range(cfg["rsi"])
                  for w in ("first", "last")]:
            try:
                f.result()
            except Exception:  # noqa: BLE001
                say("CRASH final", traceback.format_exc()[-700:])


def phase_status(base, cfg, args):
    count = collections.Counter()
    tokens = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])
    for path in base.rglob("result.json"):
        rec = session.read_json(path) or {}
        state = "ok" if rec.get("completed") else rec.get("outcome") or "empty"
        count[(rec.get("role"), rec.get("track"), rec.get("system") if state != "ok" else "", state)] += 1
        u, t = rec.get("usage") or {}, tokens[rec.get("system")]
        for i, key in enumerate(("input", "cached", "output")):
            t[i] += u.get(key) or 0
        t[3] += 1
        t[4] += rec.get("seconds") or 0
    for key, n in sorted(count.items(), key=str):
        print(*key, n)
    for s, (i, c, o, n, sec) in sorted(tokens.items(), key=str):
        print("%-12s sessions=%d input=%.1fM cached=%.0f%% output=%.2fM mean=%.0fs" % (s, n, i / 1e6, 100 * c / max(1, i), o / 1e6, sec / n))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("phase", choices=["hide", "clean", "pool", "roles", "rsi", "rsi-final", "status"])
    ap.add_argument("--set", default="main", choices=sorted(SETS))
    ap.add_argument("--systems", default=",".join(tasks.SUITE), type=lambda v: v.split(","))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--per-system", type=int, default=4)
    args = ap.parse_args()
    if isinstance(args.systems, str):
        args.systems = args.systems.split(",")
    base = config.ROOT / "v3" / args.set
    base.mkdir(parents=True, exist_ok=True)
    if args.phase != "status":
        lock = open(base / (".%s.lock" % args.phase), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    globals()["phase_" + args.phase.replace("-", "_")](base, SETS[args.set], args)


if __name__ == "__main__":
    main()
