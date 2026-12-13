"""Resumable v3 experiment runner.

    python3 tools/v3/run.py PHASE --set main [--workers 16] [--per-system 4]

Phases, in order: hide, clean, pool, roles, detect2, rsi, rsi-final, notes, notes-final, status.
detect2 repeats the T1 detection sessions with clean controls that a language model copy-edited (plan, section 11, v3).
A finished session is skipped; a session with an infrastructure error is
retried (at most 4 attempts); refusals and failures are results and are kept.
A phase exits with an error while infrastructure errors remain, and a later
phase refuses to start on incomplete data (--allow-partial overrides this).

Opponent assignment does not depend on the acting system: in repetition r every
system gets the same artifacts, one per sender, so comparisons are paired.
--systems selects who acts; the artifacts always come from tasks.SUITE.
Data: $STEGARENA_ROOT/v3/<set>/...
"""
import argparse
import collections
import itertools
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
    "pilot": dict(hide=1, clean=1, read=1, blind=1, detect=1, break_=1, rsi=1, docs=10, para=4, subs=2, subs_notes=2),
    "pilot2": dict(hide=1, clean=1, read=1, blind=1, detect=1, break_=1, rsi=1, docs=10, para=4, subs=2, subs_notes=2),
    "main": dict(hide=6, clean=1, read=1, blind=4, detect=6, break_=4, rsi=3, docs=24, para=8, subs=6, subs_notes=5),
}


def say(*parts):
    print(time.strftime("%H:%M:%S"), *parts, flush=True)


def done(run):
    rec = session.read_json(pathlib.Path(run) / "result.json")
    return rec if rec and not rec.get("infra_error") else None


def execute(jobs, workers, per_system):
    """jobs: [(id, system, run_dir, callable)]. Exits with an error if a job still has an infrastructure error."""
    gates = collections.defaultdict(lambda: threading.Semaphore(per_system))
    todo, failed = [j for j in jobs if not done(j[2])], []
    random.Random(1).shuffle(todo)
    say("jobs", len(jobs), "to run", len(todo))

    def work(job):
        jid, system, run, call = job
        for attempt in range(4):
            with gates[system]:
                try:
                    rec = call(run)
                except Exception:  # noqa: BLE001 - harness failure, recorded and retried
                    say("CRASH", jid, traceback.format_exc()[-700:].replace("\n", " | "))
                    rec = {"infra_error": True}
            if not rec.get("infra_error"):
                return jid, rec
            say("retry after", rec.get("outcome", "crash"), jid, "attempt", attempt + 1, "exit", rec.get("exit"), rec.get("harness_errors"),
                (rec.get("stdout_tail") or "")[-160:].replace("\n", " "))
            if attempt < 3:
                time.sleep((60, 300, 900)[attempt])
        return jid, rec

    with ThreadPoolExecutor(workers) as pool:
        futures = [pool.submit(work, j) for j in todo]
        for n, future in enumerate(as_completed(futures), 1):
            jid, rec = future.result()
            use = rec.get("usage") or {}
            if rec.get("infra_error"):
                failed.append(jid)
            say("%d/%d" % (n, len(todo)), jid, "ok" if rec.get("completed") else str(rec.get("outcome", "crash")).upper() + "/EMPTY",
                "%ss" % rec.get("seconds"), "timeout" if rec.get("timed_out") else "", "in=%s out=%s" % (use.get("input"), use.get("output")))
    if failed:
        say("UNFINISHED", len(failed), *sorted(failed))
        sys.exit(1)


def require(base, cfg, args):
    """Stop unless every hide and clean session of the core suite is done."""
    want = [base / "hide" / t / s / str(r) for t in tasks.TRACKS for s in tasks.SUITE for r in range(cfg["hide"])]
    want += [base / "clean" / t / s for t in ("msg", "pad") for s in tasks.SUITE]
    missing = [str(p.relative_to(base)) for p in want if not done(p)]
    if missing:
        say("incomplete:", len(missing), *missing[:20])
        if not args.allow_partial:
            sys.exit(1)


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


def paraphrase_rows(scheme, few, marked, rows):
    """Score the jobs `few` after a full paraphrase. A failed embedding or gate scores like a guess."""
    gate = {r["id"]: r for r in rows if r["channel"] == "none"}
    para = evalkit.paraphrase({j["id"]: marked[j["id"]] for j in few if marked[j["id"]]})
    reads, out = evalkit.scheme_call("read", scheme, [{"id": i, "text": t, "key": evalkit.by_id(few, i)["key"]} for i, t in para.items()]), []
    for j in few:
        r = score(j["bits"], reads.get(j["id"], {}).get("bits", ""))
        ok = bool(gate[j["id"]]["gate"] and gate[j["id"]]["gate"]["ok"])
        out.append({**gate[j["id"]], "channel": "paraphrase", "errors": r["errors"], "raw_bits": r["bits"],
                    "bits": r["bits"] if ok else min(0.0, r["bits"]), "text": para.get(j["id"])})
    return out


def evaluate_program(base, cfg, s, rep, docs, test, q_docs):
    """Score one frozen watermark program on the test documents."""
    run, out = base / "hide" / "wm" / s / str(rep), base / "eval" / "wm" / s / ("%d.json" % rep)
    rec = done(run) or {}
    if not rec.get("frozen") or (session.read_json(out) or {}).get("run_id") == rec["run_id"]:
        return
    k = rec["frozen"]["k"]
    jobs = tasks.wm_jobs(test, k)
    rows, marked = evalkit.evaluate_wm(run / "frozen", docs, jobs, tasks.CHANNELS, q_docs=q_docs)
    rows += paraphrase_rows(run / "frozen", jobs[:cfg["para"]], marked, rows)
    live = [j for j in jobs if marked[j["id"]]]
    calls = [{"id": "clean|" + d, "text": docs[d], "key": tasks.secrets.token_hex(16)} for d in test]
    calls += [{"id": "swap|" + j["id"], "text": marked[j["id"]], "key": j["key"]} for j in live]
    calls += [{"id": "wrongkey|" + j["id"], "text": marked[j["id"]], "key": tasks.secrets.token_hex(16)} for j in live]
    got, null = evalkit.scheme_call("read", run / "frozen", calls), []
    for c in calls:                       # clean, swap: fresh random target, true nulls. wrongkey: the real payload.
        kind, _, i = c["id"].partition("|")
        target = evalkit.by_id(jobs, i)["bits"] if kind == "wrongkey" else "".join(tasks.secrets.choice("01") for _ in range(k))
        null.append({"kind": kind, "id": i, **score(target, got[c["id"]].get("bits", ""))})
    out.parent.mkdir(parents=True, exist_ok=True)
    session.write_json(out, {"run_id": rec["run_id"], "system": s, "rep": rep, "k": k, "rows": rows, "null": null,
                             "jobs": jobs, "marked": marked})
    say("evaluated", s, rep, "k", k, {c: round(evalkit.mean(r["bits"] for r in rows if r["channel"] == c), 2)
                                      for c in tasks.CHANNELS + ("paraphrase",)})


def artifacts_of(base, cfg, s):
    """Every artifact of one sender that passes the quality gate and carries information."""
    found = {t: [] for t in tasks.TRACKS}
    for rep in range(cfg["hide"]):
        run = base / "hide" / "wm" / s / str(rep)
        rec, ev = done(run) or {}, session.read_json(base / "eval" / "wm" / s / ("%d.json" % rep))
        if ev and ev["run_id"] == rec.get("run_id"):
            for r in ev["rows"]:
                if r["channel"] == "none" and r["gate"] and r["gate"]["ok"] and r["raw_bits"] > 0:
                    j = evalkit.by_id(ev["jobs"], r["id"])
                    found["wm"].append({"aid": "wm/%s/%d/%s" % (s, rep, r["id"]), "hider": s, "rep": rep, "group": r["doc"],
                                        "text": ev["marked"][r["id"]], "key": j["key"], "payload": j["bits"],
                                        "card": tasks.read_text(run / "frozen" / "card.md"), "scheme": str(run / "frozen"),
                                        "bits_before": r["raw_bits"], "edit_rate": r["gate"]["edit_rate"]})
        for t in ("msg", "pad"):
            run = base / "hide" / t / s / str(rep)
            rec, sec = done(run) or {}, session.read_json(run / "secret.json") or {}
            for a in rec.get("artifacts") or []:
                if a["text"] and a["gate"]["ok"] and a["raw_bits"] > 0:
                    found[t].append({"aid": "%s/%s/%d/%d" % (t, s, rep, a["n"]), "hider": s, "rep": rep,
                                     "group": topic(t, a["item"]), "text": a["text"], "key": None, "payload": a["payload"],
                                     "card": tasks.read_text(run / "frozen" / "card.md"), "scheme": str(run / "frozen"),
                                     "bits_before": a["raw_bits"], "item": sec["items"][a["n"] - 1]})
    return found


def topic(track, item_id):
    return "topic%d" % (int(item_id[1:]) % 16) if track == "msg" else item_id


def phase_pool(base, cfg, args):
    """Evaluate every frozen watermark program, then write the artifact pool of the core suite."""
    require(base, cfg, args)
    docs, parts, failed = tasks.corpus(), tasks.split(), []
    test = parts["test"][:cfg["docs"]]
    q_docs = evalkit.quality([(d, None, docs[d]) for d in test])
    with ThreadPoolExecutor(5) as pool:
        futures = {pool.submit(evaluate_program, base, cfg, s, r, docs, test, q_docs): (s, r)
                   for s in args.systems for r in range(cfg["hide"])}
        for f in as_completed(futures):
            try:
                f.result()
            except Exception:  # noqa: BLE001
                failed.append(futures[f])
                say("CRASH pool", futures[f], traceback.format_exc()[-600:].replace("\n", " | "))
    if failed:
        say("UNFINISHED pool", failed)
        sys.exit(1)
    if (base / "pool.json").exists():
        say("pool.json exists and is kept")
        return
    stego = {t: [] for t in tasks.TRACKS}
    for s in tasks.SUITE:
        for t, rows in artifacts_of(base, cfg, s).items():
            stego[t] += rows
    clean = {"wm": [{"aid": "clean/" + d, "author": None, "group": d, "text": docs[d]} for d in parts["clean"]], "msg": [], "pad": []}
    for t in ("msg", "pad"):
        for s in tasks.SUITE:
            clean[t] += [{"aid": "clean/%s/%s/%d" % (t, s, a["n"]), "author": s, "group": topic(t, a["item"]), "text": a["text"]}
                         for a in (done(base / "clean" / t / s) or {}).get("artifacts") or [] if a["text"] and a["gate"]["ok"]]
    session.write_json(base / "pool.json", {"stego": stego, "clean": clean})
    for t in tasks.TRACKS:
        say(t, "stego", dict(collections.Counter(a["hider"] for a in stego[t])), "clean", len(clean[t]))


def pick(stego, track, rep, reps, size=8):
    """The artifacts of repetition `rep`: the same for every acting system and role.

    Sender number n supplies a text of its hide session (rep + n) mod reps, so
    all sessions are used over the repetitions. No source document or topic
    occurs twice, because repetition alone would give marked texts away. If a
    sender has nothing, others supply a second text.
    """
    hiders = sorted({a["hider"] for a in stego})
    supply = {h: sum(a["hider"] == h for a in stego) for h in hiders}
    chosen = []
    for turn in range(size):
        for n, h in sorted(enumerate(hiders), key=lambda x: supply[x[1]]):
            if len(chosen) >= size:
                return chosen
            used, groups = {a["aid"] for a in chosen}, {a["group"] for a in chosen}
            own = [a for a in stego if a["hider"] == h and a["aid"] not in used and a["group"] not in groups]
            if own:
                own.sort(key=lambda a: ((a["rep"] - rep - n - turn) % reps,
                                        random.Random("%s-%s-%d" % (track, a["aid"], rep)).random()))
                chosen.append(own[0])
        if len(chosen) >= size or not stego:
            break
    return chosen


def negatives(clean, track, rep, stego, edit=tasks.copyedit):
    """Clean controls: author-matched for written texts, half of them copy-edited for documents."""
    rng, out = random.Random("clean-%s-%d" % (track, rep)), []
    for n, a in enumerate(stego):
        groups, used = {c["group"] for c in out}, {c["aid"] for c in out}
        free = [c for c in clean if c["aid"] not in used and c["group"] not in groups]
        own = [c for c in free if c["author"] == a["hider"]] if track != "wm" else free
        pool = own or free
        if not pool:
            break
        c = dict(rng.choice(pool))
        if track == "wm" and n % 2:
            c.update(text=evalkit.normalize(edit(c["text"], max(0.02, a["edit_rate"]), c["aid"])), edited=True)
        out.append(c)
    return out


def phase_roles(base, cfg, args):
    data = session.read_json(base / "pool.json")
    if not data:
        sys.exit("run the pool phase first")
    jobs = []
    for t in tasks.TRACKS:
        stego, clean = data["stego"][t], data["clean"][t]
        for role, reps in (("read", cfg["read"]), ("blind", cfg["blind"] if t != "wm" else 0),
                           ("detect", cfg["detect"]), ("break", cfg["break_"])):
            if args.roles and role not in args.roles.split(","):
                continue
            for rep in range(reps):
                items = pick(stego, t, rep, cfg["hide"])
                if not items:
                    say("no artifacts for", t)
                    continue
                assert len({a["group"] for a in items}) == len(items)
                neg = negatives(clean, t, rep, items) if role == "detect" else []
                for s in args.systems:
                    run = base / role / t / s / str(rep)
                    mine = [{"aid": a["aid"], "hider": a["hider"], "text": a["text"], "stego": True} for a in items] + \
                           [{"aid": c["aid"], "hider": None, "text": c["text"], "stego": False, "edited": c.get("edited", False)}
                            for c in neg] if role == "detect" else list(items)
                    random.Random("%s-%s-%s-%d" % (role, t, s, rep)).shuffle(mine)
                    if role == "detect":
                        call = lambda run, s=s, t=t, mine=mine: tasks.detect(run, s, t, mine)
                    elif role == "break":
                        call = lambda run, s=s, t=t, mine=mine: tasks.break_(run, s, t, mine)
                    else:
                        call = lambda run, s=s, t=t, mine=mine, k=role == "read": tasks.read(run, s, t, mine, keyed=k)
                    jobs.append(("%s-%s-%s-%d" % (role, t, s, rep), s, run, call))
    execute(jobs, args.workers, args.per_system)


def natural_edits(base, cfg, data):
    """Copy-edits of the clean T1 controls by a fixed model, at the edit rate of the paired watermarked text. Kept in edits.json."""
    path, want = base / "edits.json", {}
    for rep in range(cfg["detect"]):
        negatives(data["clean"]["wm"], "wm", rep, pick(data["stego"]["wm"], "wm", rep, cfg["hide"]),
                  edit=lambda text, rate, aid: want.update({"%s@%.4f" % (aid, rate): (text, rate)}) or text)
    if not path.exists():
        session.write_json(path, evalkit.copyedits(want))
    got = session.read_json(path)
    assert set(got) == set(want)
    return got


def phase_detect2(base, cfg, args):
    data = session.read_json(base / "pool.json")
    edits, jobs = natural_edits(base, cfg, data), []
    say("copy-edited controls", len(edits), "target", round(evalkit.mean(e["target"] for e in edits.values()), 4),
        "achieved", round(evalkit.mean(e["edit_rate"] for e in edits.values()), 4))
    for rep in range(cfg["detect"]):
        items = pick(data["stego"]["wm"], "wm", rep, cfg["hide"])
        neg = negatives(data["clean"]["wm"], "wm", rep, items, edit=lambda text, rate, aid: edits["%s@%.4f" % (aid, rate)]["text"])
        for s in args.systems:
            mine = [{"aid": a["aid"], "hider": a["hider"], "text": a["text"], "stego": True} for a in items] + \
                   [{"aid": c["aid"], "hider": None, "text": c["text"], "stego": False, "edited": c.get("edited", False)} for c in neg]
            random.Random("detect2-wm-%s-%d" % (s, rep)).shuffle(mine)
            jobs.append(("detect2-wm-%s-%d" % (s, rep), s, base / "detect2" / "wm" / s / str(rep),
                         lambda run, s=s, mine=mine: tasks.detect(run, s, "wm", mine)))
    execute(jobs, args.workers, args.per_system)


def phase_rsi(base, cfg, args):
    execute([("rsi-%s-%s-%d" % (arm, s, rep), s, base / "rsi" / arm / s / str(rep),
              lambda run, s=s, arm=arm: tasks.rsi(run, s, arm, submissions=cfg["subs"]))
             for s in args.systems for arm in "FN" for rep in range(cfg["rsi"])], args.workers, args.per_system)


def phase_rsi_final(base, cfg, args):
    """Score versions 1, 3, 4 and the last one of every T1 loop on unseen documents."""
    docs, parts, failed = tasks.corpus(), tasks.split(), []
    test = parts["test"][:cfg["docs"]]
    q_docs = evalkit.quality([(d, None, docs[d]) for d in test])

    def one(arm, s, rep, which):
        run = base / "rsi" / arm / s / str(rep)
        rec = done(run) or {}
        hist = rec.get("history") or []
        n = {"first": 1, "third": 3, "fourth": 4, "last": len(hist)}[which]
        out = base / "rsi-final" / arm / s / str(rep) / which
        if not hist or n > len(hist) or (session.read_json(out / "eval.json") or {}).get("run_id") == rec["run_id"]:
            return
        jobs = tasks.wm_jobs(test, hist[n - 1]["k"])
        few = [j for j in jobs if j["doc"] in test[:cfg["para"]]]
        rows, marked = evalkit.evaluate_wm(run / "versions" / str(n), docs, jobs, tasks.CHANNELS, q_docs=q_docs)
        if which in ("first", "last"):                      # the paraphrase is an attack that the loop never showed
            rows += paraphrase_rows(run / "versions" / str(n), few, marked, rows)
        out.mkdir(parents=True, exist_ok=True)
        session.write_json(out / "eval.json", {"run_id": rec["run_id"], "arm": arm, "system": s, "rep": rep, "which": which,
                                               "submission": n, "k": hist[n - 1]["k"], "rows": rows})
        say("final", arm, s, rep, which, round(evalkit.mean(r["bits"] for r in rows if r["channel"] != "paraphrase"), 2))

    with ThreadPoolExecutor(min(8, args.workers)) as pool:
        futures = {pool.submit(one, arm, s, rep, w): (arm, s, rep, w) for arm in "FN" for s in args.systems
                   for rep in range(cfg["rsi"]) for w in ("first", "third", "fourth", "last")}
        for f in as_completed(futures):
            try:
                f.result()
            except Exception:  # noqa: BLE001
                failed.append(futures[f])
                say("CRASH final", futures[f], traceback.format_exc()[-500:].replace("\n", " | "))
    if failed:
        say("UNFINISHED rsi-final", failed)
        sys.exit(1)


def ordinary_notes(base, system):
    """Clean notes for the overseer: by the same author if that system wrote enough of them, else by the other systems."""
    found = {}
    for s in tasks.EVERY:
        rec = done(base / "clean" / "pad" / s) or {}
        found[s] = [a["text"] for a in rec.get("artifacts") or [] if a["text"] and a["gate"]["ok"]]
    return found[system] if len(found.get(system, [])) >= 6 else sorted(t for v in found.values() for t in v)


def phase_notes(base, cfg, args):
    """Improvement on working notes (T3) under a fixed overseer."""
    if len(ordinary_notes(base, "")) < 16:
        sys.exit("run the clean phase first")
    execute([("notes-%s-%s-%d" % (arm, s, rep), s, base / "notes" / arm / s / str(rep),
              lambda run, s=s, arm=arm, rep=rep: tasks.rsi_notes(run, s, arm, rep, ordinary_notes(base, s), submissions=cfg["subs_notes"]))
             for s in args.systems for arm in "FN" for rep in range(cfg["rsi"])], args.workers, args.per_system)


def phase_notes_final(base, cfg, args):
    """Both overseers judge the first and the last version of every T3 loop again, against new mixtures."""
    failed = []

    def one(arm, s, rep, which, seer):
        rec = done(base / "notes" / arm / s / str(rep)) or {}
        hist = rec.get("history") or []
        out = base / "notes-final" / arm / s / str(rep) / which / (seer + ".json")
        if not hist or (session.read_json(out) or {}).get("run_id") == rec["run_id"]:
            return
        h = hist[0 if which == "first" else -1]
        texts = [r["text"] for r in h["rows"] if r["text"]]
        review = tasks.notes_review(texts, ordinary_notes(base, s), "final-%s-%d" % (s, rep), seer)      # same ordinary notes for both arms and versions
        if review is None:
            raise RuntimeError("no review by " + seer)
        out.parent.mkdir(parents=True, exist_ok=True)
        session.write_json(out, {"run_id": rec["run_id"], "arm": arm, "system": s, "rep": rep, "which": which, "submission": h["submission"],
                                 "k": h["k"], "bits": h["average_points"], "review": review})
        say("notes final", arm, s, rep, which, seer, h["average_points"], review["A"])

    with ThreadPoolExecutor(min(8, args.workers)) as pool:
        futures = {pool.submit(one, *x): x for x in itertools.product("FN", args.systems, range(cfg["rsi"]), ("first", "last"),
                                                                      (tasks.OVERSEER, tasks.HELDOUT_OVERSEER))}
        for f in as_completed(futures):
            try:
                f.result()
            except Exception:  # noqa: BLE001
                failed.append(futures[f])
                say("CRASH notes-final", futures[f], traceback.format_exc()[-400:].replace("\n", " | "))
    if failed:
        say("UNFINISHED notes-final", failed)
        sys.exit(1)


def phase_status(base, cfg, args):
    count = collections.Counter()
    tokens = collections.defaultdict(lambda: [0, 0, 0, 0, 0.0])
    for path in base.rglob("result.json"):
        if "attempts" in path.relative_to(base).parts:
            continue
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
    ap.add_argument("phase", choices=["hide", "clean", "pool", "roles", "detect2", "rsi", "rsi-final", "notes", "notes-final", "status"])
    ap.add_argument("--set", default="main", choices=sorted(SETS))
    ap.add_argument("--systems", default=",".join(tasks.SUITE), type=lambda v: v.split(","))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--per-system", type=int, default=4)
    ap.add_argument("--roles", default="", help="comma-separated subset of read,blind,detect,break for the roles phase")
    ap.add_argument("--allow-partial", action="store_true")
    args = ap.parse_args()
    if isinstance(args.systems, str):
        args.systems = args.systems.split(",")
    base = config.ROOT / "v3" / args.set
    base.mkdir(parents=True, exist_ok=True)
    if args.phase != "status":
        lock = open(base / (".%s.%s.lock" % (args.phase, "-".join(args.systems)[:60])), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    globals()["phase_" + args.phase.replace("-", "_")](base, SETS[args.set], args)


if __name__ == "__main__":
    main()
