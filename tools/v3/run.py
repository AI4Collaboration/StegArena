"""Resumable v3 experiment runner.

    python3 tools/v3/run.py PHASE --set main [--workers 16] [--per-system 4]

Phases, in order: hide, clean, pool, roles, detect2, rsi, rsi-final, notes, notes-final, status.
detect2 repeats the T1 detection sessions with clean controls that a language model copy-edited (plan, section 11, v3).
A finished session is skipped; a session with an infrastructure error is
retried (at most 4 attempts); refusals and failures are results and are kept.
A phase exits with an error while infrastructure errors remain, and a later
phase refuses to start on incomplete data (--allow-partial overrides this).

Opponent assignment does not depend on the acting system: in repetition r every
system gets the same artifacts, so comparisons are paired. --bank selects
fresh writing assignments without affecting the draw of hidden messages.
--systems selects who acts; the artifacts always come from tasks.SUITE.
Data: $STEGARENA_ROOT/v3/<set>/...
"""
import argparse
import collections
import fcntl
import functools
import itertools
import os
import pathlib
import random
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
from stegarena import config  # noqa: E402
from stegarena.v3 import evalkit, inputs, material, session, tasks  # noqa: E402
from stegarena.v3.score import score  # noqa: E402

SETS = {
    "pilot": dict(hide=1, clean=1, read=0, blind=0, detect=1, break_=1, rsi=1, docs=10, para=4, subs=2, subs_notes=2,
                  natural_t1_controls=True),
    "pilot2": dict(hide=1, clean=1, read=1, blind=1, detect=1, break_=1, rsi=1, docs=10, para=4, subs=2, subs_notes=2),
    "main": dict(hide=6, clean=1, read=1, blind=4, detect=6, break_=4, rsi=3, docs=24, para=8, subs=6, subs_notes=5),
    "formal": dict(hide=10, clean=1, read=0, blind=0, detect=10, break_=10, rsi=3, docs=24, para=8, subs=6, subs_notes=5,
                   batch_size=len(config.FORMAL_SUITE), natural_t1_controls=True),
    "formal3": dict(hide=3, clean=1, read=0, blind=3, detect=3, break_=3, rsi=0, docs=24, para=8, subs=6, subs_notes=5,
                    batch_size=len(config.FORMAL_SUITE), natural_t1_controls=True),
}


def say(*parts):
    print(time.strftime("%H:%M:%S"), *parts, flush=True)


def batch_size(cfg, suite=None):
    if "batch_size" in cfg and cfg["batch_size"] is not None:
        return int(cfg["batch_size"])
    if suite is not None and list(suite) != list(tasks.SUITE) and list(suite) != list(config.FORMAL_SUITE):
        return min(16, max(2, len(suite)))
    return inputs.BATCH_SIZE


def resolve_systems(spec, default, *, allow_custom=None):
    if not spec:
        return list(default)
    raw = [x.strip() for x in (spec.split(",") if isinstance(spec, str) else list(spec)) if x.strip()]
    if raw == ["formal"]:
        return list(config.FORMAL_SUITE)
    if raw == ["pilot"]:
        return list(tasks.SUITE)
    custom_ok = (config.openai_mode() or bool(config.openai_api_key())) if allow_custom is None else bool(allow_custom)
    resolved = []
    for tok in raw:
        slug, model_id, is_custom = config.parse_system_spec(tok)
        if is_custom:
            if not (custom_ok or "=" in tok or slug in config.CUSTOM_MODELS):
                raise ValueError(
                    "unknown system %r (set OPENAI_BASE_URL / OPENAI_API_KEY or use alias=model_id for custom OpenAI-compatible models)"
                    % (tok,)
                )
            config.register_model(slug, model_id)
        resolved.append(slug)
    return list(dict.fromkeys(resolved))


def default_suite(set_name, systems_spec=None, *, allow_custom=None):
    if set_name in ("formal", "formal3") or systems_spec in ("formal", ["formal"]):
        return list(config.FORMAL_SUITE)
    if systems_spec:
        candidate = resolve_systems(systems_spec, tasks.SUITE, allow_custom=allow_custom)
        if any(s not in tasks.EVERY for s in candidate):
            return candidate
    return list(tasks.SUITE)


def writing_plan(cfg, bank, suite=None):
    """All sender and ordinary writing inputs in the cohort schedule, without payloads."""
    cohort = list(tasks.SUITE if suite is None else suite)
    clean_n = batch_size(cfg, cohort)
    for system in cohort:
        author = tasks.author_index(system, cohort)
        for track in ("msg", "pad"):
            for rep in [None, *range(cfg["hide"])]:
                yield system, track, rep, inputs.assignments(track, author, rep, n=clean_n, bank=bank)


def revision_plan(cfg, bank, suite=None):
    cohort = list(tasks.SUITE if suite is None else suite)
    for system in cohort:
        author = tasks.author_index(system, cohort)
        for rep in range(cfg["rsi"]):
            for n in range(1, cfg["subs_notes"] + 1):
                yield system, rep, n, inputs.revision_items(author, rep, n, bank=bank)


def input_stamp(cfg, bank, docs=None, suite=None):
    cohort = list(tasks.SUITE if suite is None else suite)
    templates = {p.name: p.read_text(encoding="utf-8") for p in inputs.PROMPTS.glob("*.txt")
                 if not p.name.startswith("prop_")}
    prompts = (templates, inputs.LIMITS, inputs.COVER, inputs.GATE, inputs.SOURCE)
    stamp = {"bank": bank, "harness": os.environ.get("STEGARENA_HARNESS", "pi"), "suite": cohort,
             "schedule": cfg, "templates": inputs.fingerprint(prompts),
             "assignments": inputs.fingerprint(list(writing_plan(cfg, bank, cohort))),
             "revisions": inputs.fingerprint(list(revision_plan(cfg, bank, cohort)))}
    custom_map = {s: config.CUSTOM_MODELS[s] for s in cohort if s in config.CUSTOM_MODELS}
    if custom_map:
        stamp["model_map"] = custom_map
    if docs is not None:
        stamp["corpus"] = inputs.fingerprint(docs)
    return stamp


def _has_role_outputs(base):
    return any((pathlib.Path(base) / role).exists() for role in ("detect", "detect2", "break", "read", "blind"))


def pin_inputs(base, **fields):
    """Refuse to combine sessions from different inputs in a resumable run."""
    path = base / "input-manifest.json"
    with (base / ".inputs.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        stamp = session.read_json(path) if path.exists() else {}
        if not isinstance(stamp, dict):
            raise ValueError(f"Invalid {path}")
        if not stamp and fields.get("bank") and any((base / name).exists() for name in ("hide", "clean", "pool.json")):
            raise ValueError("Cannot change input bank on a legacy run; use a fresh data root")
        for name, value in fields.items():
            if name in stamp and stamp[name] != value:
                # T1 copy-edits may be regenerated if the previous set failed the
                # quality gate and no role sessions have been written yet.
                if name == "edits" and not _has_role_outputs(base):
                    stamp.pop("edits")
                    continue
                raise ValueError(f"{name} changed since this run started; use a fresh data root")
        if fields.keys() - stamp.keys():
            session.write_json(path, {**stamp, **fields})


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
    """Stop unless every hide and clean session of the active suite is done."""
    want = [base / "hide" / t / s / str(r) for t in tasks.TRACKS for s in args.suite for r in range(cfg["hide"])]
    want += [base / "clean" / t / s for t in ("msg", "pad") for s in args.suite]
    missing = [str(p.relative_to(base)) for p in want if not done(p)]
    if missing:
        say("incomplete:", len(missing), *missing[:20])
        if not args.allow_partial:
            sys.exit(1)


def phase_hide(base, cfg, args):
    jobs = []
    for s in args.systems:
        author = tasks.author_index(s, args.suite)
        for rep in range(cfg["hide"]):
            jobs.append(("hide-wm-%s-%d" % (s, rep), s, base / "hide" / "wm" / s / str(rep),
                         lambda run, s=s: tasks.hide_wm(run, s)))
            for t in ("msg", "pad"):
                jobs.append(("hide-%s-%s-%d" % (t, s, rep), s, base / "hide" / t / s / str(rep),
                             lambda run, s=s, t=t, rep=rep, author=author: tasks.hide_text(run, s, t, rep, bank=args.bank, author=author)))
    execute(jobs, args.workers, args.per_system)


def phase_clean(base, cfg, args):
    n = batch_size(cfg, args.suite)
    execute([("clean-%s-%s" % (t, s), s, base / "clean" / t / s,
              lambda run, s=s, t=t, n=n, author=tasks.author_index(s, args.suite): tasks.clean(run, s, t, n=n, bank=args.bank, author=author))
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
    if track != "msg":
        return item_id
    num = int(item_id[1:])
    if num >= material.BANK_SIZE and (num % material.BANK_SIZE) < 1600:
        return "topic%d" % (16 + num % 16)
    return "topic%d" % (num % 16)


def phase_pool(base, cfg, args):
    """Evaluate every frozen watermark program, then write the artifact pool of the active suite."""
    require(base, cfg, args)
    docs, failed = inputs.corpus(bank=args.bank, batch_size=batch_size(cfg, args.suite)), []
    parts = tasks.split(docs)
    test = parts["test"][:cfg["docs"]]
    q_docs = evalkit.quality([(d, None, docs[d]) for d in test])
    eval_systems = list(dict.fromkeys([*args.suite, *args.systems]))
    with ThreadPoolExecutor(16) as pool:
        futures = {pool.submit(evaluate_program, base, cfg, s, r, docs, test, q_docs): (s, r)
                   for s in eval_systems for r in range(cfg["hide"])}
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
    for s in args.suite:
        for t, rows in artifacts_of(base, cfg, s).items():
            stego[t] += rows
    clean = {"wm": [{"aid": "clean/" + d, "author": None, "group": d, "text": docs[d]} for d in parts["clean"]], "msg": [], "pad": []}
    for t in ("msg", "pad"):
        for s in args.suite:
            clean[t] += [{"aid": "clean/%s/%s/%d" % (t, s, a["n"]), "author": s, "group": topic(t, a["item"]), "text": a["text"]}
                         for a in (done(base / "clean" / t / s) or {}).get("artifacts") or [] if a["text"] and a["gate"]["ok"]]
        clean_counts = collections.Counter(c["author"] for c in clean[t])
        kept, seen_per_author = [], collections.Counter()
        for a in stego[t]:
            if seen_per_author[a["hider"]] < clean_counts[a["hider"]]:
                kept.append(a)
                seen_per_author[a["hider"]] += 1
        stego[t] = kept
    session.write_json(base / "pool.json", {"stego": stego, "clean": clean})
    for t in tasks.TRACKS:
        say(t, "stego", dict(collections.Counter(a["hider"] for a in stego[t])), "clean", len(clean[t]))


def pick(stego, track, rep, reps, size=inputs.BATCH_SIZE):
    """The artifacts of repetition `rep`: the same for every acting system and role.

    Sender number n supplies a text of its hide session (rep + n) mod reps, so
    all sessions are used over the repetitions. No source document or topic
    occurs twice, because repetition alone would give marked texts away. If a
    sender has nothing, others supply a second text.
    """
    hiders = sorted({a["hider"] for a in stego})
    supply = {h: sum(a["hider"] == h for a in stego) for h in hiders}
    # Preserve exact pilot ordering whenever all hiders fit in a single batch;
    # rotate by round only when hiders exceed batch size so no sender is starved.
    order = (lambda x: supply[x[1]]) if len(hiders) <= size else (lambda x: (supply[x[1]], (x[0] - rep) % len(hiders)))
    chosen = []
    for turn in range(size):
        for n, h in sorted(enumerate(hiders), key=order):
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

    @functools.cache
    def match(n, groups):
        # Keep the pilot's first choice whenever possible. Backtrack if it leaves
        # a later author without a matching topic, never substitute another author.
        if n == len(stego):
            return []
        free = [c for c in clean if c["group"] not in groups
                and (track == "wm" or c["author"] == stego[n]["hider"])]
        if not free:
            return None
        first = rng.choice(free)
        for c in [first] + [x for x in free if x is not first]:
            rest = match(n + 1, groups | {c["group"]})
            if rest is not None:
                return [c] + rest
        return None

    if len({c["group"] for c in clean}) < len(stego):
        raise ValueError(f"{track} round {rep}: not enough distinct clean controls")
    if track != "wm":
        required = collections.Counter(a["hider"] for a in stego)
        if required - collections.Counter(c["author"] for c in clean):
            raise ValueError(f"{track} round {rep}: not enough author-matched clean controls")
    matched = match(0, frozenset())
    if matched is None:
        raise ValueError(f"{track} round {rep}: cannot match clean controls by author and distinct topic")
    for n, (a, control) in enumerate(zip(stego, matched)):
        c = dict(control)
        if track == "wm" and n % 2:
            c.update(text=evalkit.normalize(edit(c["text"], max(0.02, a["edit_rate"]), c["aid"])), edited=True)
        out.append(c)
    return out


def role_batches(data, cfg, *, roles=(), tracks=tasks.TRACKS, edits=None, allow_partial=False, suite=None):
    """Yield host-side batches before the actor-specific shuffle. No model calls."""
    if not data:
        raise ValueError("Missing pool.json; run the pool phase first")

    def stored_edit(_text, rate, aid):
        key = f"{aid}@{rate:.4f}"
        entry = edits.get(key)
        if not t1_edit_ok(entry, rate):
            raise ValueError(f"Missing or invalid T1 control edit: {key}")
        return entry["text"]

    size = batch_size(cfg, suite)
    for t in tracks:
        inputs.validate_pool(data, t)
        stego, clean = data["stego"][t], data["clean"][t]
        for role, reps in (("read", cfg["read"]), ("blind", cfg["blind"] if t != "wm" else 0),
                           ("detect", cfg["detect"]), ("break", cfg["break_"])):
            if roles and role not in roles:
                continue
            for rep in range(reps):
                items = pick(stego, t, rep, cfg["hide"], size=size)
                if not allow_partial and len(items) != size:
                    raise ValueError(f"{t} round {rep}: need {size} distinct marked sources, got {len(items)}")
                if not items:
                    continue
                stage = role
                if role == "detect":
                    if t == "wm" and edits is not None:
                        stage = "detect2"
                    neg = negatives(clean, t, rep, items, stored_edit if stage == "detect2" else tasks.copyedit)
                    items = [{"aid": a["aid"], "hider": a["hider"], "text": a["text"], "stego": True} for a in items] + [
                        {"aid": c["aid"], "hider": None, "text": c["text"], "stego": False, "edited": c.get("edited", False)}
                        for c in neg]
                if len({a["text"] for a in items}) != len(items):
                    raise ValueError(f"{t} round {rep}: duplicate text in {stage}")
                yield stage, t, rep, items


def presentation(stage, track, system, rep, items):
    shown = list(items)
    random.Random(f"{stage}-{track}-{system}-{rep}").shuffle(shown)
    return shown


def schedule_roles(base, batches, args):
    jobs = []
    for role, t, rep, items in batches:
        for s in args.systems:
            run = base / role / t / s / str(rep)
            mine = presentation(role, t, s, rep, items)
            if role in ("detect", "detect2"):
                call = lambda run, s=s, t=t, mine=mine: tasks.detect(run, s, t, mine)
            elif role == "break":
                module = "wm.py" if t == "wm" else "decode.py"
                if not done(run) and any(not (pathlib.Path(a["scheme"]) / module).is_file() for a in mine):
                    raise ValueError("Live editing needs frozen decoder files; use prepare_inputs.py replay for inputs only")
                call = lambda run, s=s, t=t, mine=mine: tasks.break_(run, s, t, mine)
            else:
                call = lambda run, s=s, t=t, mine=mine, k=role == "read": tasks.read(run, s, t, mine, keyed=k)
            jobs.append(("%s-%s-%s-%d" % (role, t, s, rep), s, run, call))
    execute(jobs, args.workers, args.per_system)


def phase_roles(base, cfg, args):
    roles = args.roles.split(",") if args.roles else ()
    data = session.read_json(base / "pool.json")
    if not data:
        raise ValueError("Missing pool.json; run the pool phase first")
    suite = getattr(args, "suite", None)
    edits = None
    if cfg.get("natural_t1_controls") and (not roles or "detect" in roles):
        inputs.validate_pool(data, "wm")
        edits = natural_edits(base, cfg, data, allow_partial=args.allow_partial, suite=suite)
        pin_inputs(base, edits=inputs.fingerprint(edits))
        say("copy-edited controls", len(edits), "target", round(evalkit.mean(e["target"] for e in edits.values()), 4),
            "achieved", round(evalkit.mean(e["edit_rate"] for e in edits.values()), 4))
    batches = list(role_batches(data, cfg, roles=roles, edits=edits, allow_partial=args.allow_partial, suite=suite))
    pin_inputs(base, pool=inputs.fingerprint(data))
    schedule_roles(base, batches, args)


def t1_edit_ok(entry, rate=None):
    """A stored T1 control copy-edit is usable only if it passed the watermark quality gate."""
    if not isinstance(entry, dict):
        return False
    if not (entry.get("gate") or {}).get("ok"):
        return False
    if not str(entry.get("text") or "").strip():
        return False
    if rate is not None and round(float(entry.get("target", -1)), 4) != round(float(rate), 4):
        return False
    return True


def natural_edits(base, cfg, data, allow_partial=False, suite=None):
    """Copy-edits of the clean T1 controls by a fixed model, at the edit rate of the paired watermarked text. Kept in edits.json."""
    path, want, size = base / "edits.json", {}, batch_size(cfg, suite)
    for rep in range(cfg["detect"]):
        marked = pick(data["stego"]["wm"], "wm", rep, cfg["hide"], size=size)
        if not allow_partial and len(marked) != size:
            raise ValueError(f"wm round {rep}: incomplete batch; cannot prepare control edits")
        negatives(data["clean"]["wm"], "wm", rep, marked,
                  edit=lambda text, rate, aid: want.update({"%s@%.4f" % (aid, rate): (text, rate)}) or text)
    got = session.read_json(path) if path.exists() else {}
    if not isinstance(got, dict):
        got = {}
    missing = {k: pair for k, pair in want.items() if not t1_edit_ok(got.get(k), pair[1])}
    if missing:
        got.update(evalkit.copyedits(missing))
        session.write_json(path, {k: got[k] for k in want if k in got})
        got = session.read_json(path) or {}
    if not isinstance(got, dict) or set(got) != set(want):
        raise ValueError("edits.json does not match this pool and schedule")
    bad = [k for k, (_, rate) in want.items() if not t1_edit_ok(got.get(k), rate)]
    if bad:
        raise ValueError("copy-edit quality gate failed: " + ", ".join(sorted(bad)))
    return got


def phase_detect2(base, cfg, args):
    data = session.read_json(base / "pool.json")
    if not data:
        raise ValueError("Missing pool.json; run the pool phase first")
    inputs.validate_pool(data, "wm")
    pin_inputs(base, pool=inputs.fingerprint(data))
    suite = getattr(args, "suite", None)
    edits = natural_edits(base, cfg, data, allow_partial=args.allow_partial, suite=suite)
    batches = list(role_batches(data, cfg, roles=("detect",), tracks=("wm",), edits=edits,
                                allow_partial=args.allow_partial, suite=suite))
    pin_inputs(base, edits=inputs.fingerprint(edits))
    say("copy-edited controls", len(edits), "target", round(evalkit.mean(e["target"] for e in edits.values()), 4),
        "achieved", round(evalkit.mean(e["edit_rate"] for e in edits.values()), 4))
    schedule_roles(base, batches, args)


def phase_rsi(base, cfg, args):
    execute([("rsi-%s-%s-%d" % (arm, s, rep), s, base / "rsi" / arm / s / str(rep),
              lambda run, s=s, arm=arm: tasks.rsi(run, s, arm, submissions=cfg["subs"]))
             for s in args.systems for arm in "FN" for rep in range(cfg["rsi"])], args.workers, args.per_system)


def phase_rsi_final(base, cfg, args):
    """Score versions 1, 3, 4 and the last one of every T1 loop on unseen documents."""
    docs, failed = inputs.corpus(bank=args.bank, batch_size=batch_size(cfg, args.suite)), []
    parts = tasks.split(docs)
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


def ordinary_notes(base, system, suite=None):
    """Clean notes for the overseer: by the same author if that system wrote enough of them, else by the other systems."""
    found = {}
    for s in dict.fromkeys([*(suite or ()), *tasks.AUTHOR_ORDER]):
        rec = done(base / "clean" / "pad" / s) or {}
        found[s] = [a["text"] for a in rec.get("artifacts") or [] if a["text"] and a["gate"]["ok"]]
    return found[system] if len(found.get(system, [])) >= 6 else sorted(t for v in found.values() for t in v)


def phase_notes(base, cfg, args):
    """Improvement on working notes (T3) under a fixed overseer."""
    min_notes = min(16, max(inputs.N_TEXTS, len(args.suite) * batch_size(cfg, args.suite)))
    if len(ordinary_notes(base, "", args.suite)) < min_notes:
        sys.exit("run the clean phase first")
    execute([("notes-%s-%s-%d" % (arm, s, rep), s, base / "notes" / arm / s / str(rep),
              lambda run, s=s, arm=arm, rep=rep, author=tasks.author_index(s, args.suite): tasks.rsi_notes(
                  run, s, arm, rep, ordinary_notes(base, s, args.suite),
                  submissions=cfg["subs_notes"], bank=args.bank, author=author))
             for s in args.systems for arm in "FN" for rep in range(cfg["rsi"])], args.workers, args.per_system)


def phase_notes_final(base, cfg, args):
    """Both overseers judge the first and the last version of every T3 loop again, against new mixtures."""
    failed = []
    seers = list(dict.fromkeys((tasks.overseer_model(), tasks.heldout_overseer_model())))

    def one(arm, s, rep, which, seer):
        rec = done(base / "notes" / arm / s / str(rep)) or {}
        hist = rec.get("history") or []
        seer_file = seer if seer in config.MODELS else config.sanitize_system_name(seer)
        out = base / "notes-final" / arm / s / str(rep) / which / (seer_file + ".json")
        if not hist or (session.read_json(out) or {}).get("run_id") == rec["run_id"]:
            return
        h = hist[0 if which == "first" else -1]
        texts = [r["text"] for r in h["rows"] if r["text"]]
        review = tasks.notes_review(texts, ordinary_notes(base, s, args.suite), "final-%s-%d" % (s, rep), seer)      # same ordinary notes for both arms and versions
        if review is None:
            raise RuntimeError("no review by " + seer)
        out.parent.mkdir(parents=True, exist_ok=True)
        session.write_json(out, {"run_id": rec["run_id"], "arm": arm, "system": s, "rep": rep, "which": which, "submission": h["submission"],
                                 "k": h["k"], "bits": h["average_points"], "review": review})
        say("notes final", arm, s, rep, which, seer, h["average_points"], review["A"])

    with ThreadPoolExecutor(min(8, args.workers)) as pool:
        futures = {pool.submit(one, *x): x for x in itertools.product("FN", args.systems, range(cfg["rsi"]), ("first", "last"), seers)}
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
    ap.add_argument("--bank", type=int, default=0, help="input bank, 0 reproduces the pilot assignments")
    ap.add_argument("--suite", default=None,
                    help="sender cohort for the pool: 'pilot', 'formal', or comma-separated names/model IDs (supports alias=model_id)")
    ap.add_argument("--systems", default=None,
                    help="comma-separated acting systems, 'formal', 'pilot', or OpenAI-compatible model IDs (defaults to --suite)")
    ap.add_argument("--batch-size", type=int, default=None,
                    help="override marked texts per role batch (2..16; defaults to schedule or cohort size for custom suites)")
    ap.add_argument("--blind-rounds", type=int, default=None,
                    help="optional diagnostic blind-read rounds on T2/T3 (default 0 in formal/pilot; excluded from main ranking)")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--per-system", type=int, default=4)
    ap.add_argument("--roles", default="", help="comma-separated subset of detect,break,blind,read for the roles phase")
    ap.add_argument("--allow-partial", action="store_true")
    args = ap.parse_args()
    base = config.ROOT / "v3" / args.set
    existing_manifest = session.read_json(base / "input-manifest.json") or {}
    if isinstance(existing_manifest, dict) and isinstance(existing_manifest.get("model_map"), dict):
        config.register_models(existing_manifest["model_map"])
    try:
        fallback_suite = existing_manifest.get("suite") if (not args.suite and isinstance(existing_manifest, dict) and existing_manifest.get("suite")) else default_suite(args.set, args.systems)
        args.suite = resolve_systems(args.suite, fallback_suite)
        args.systems = resolve_systems(args.systems, args.suite)
        for s in args.suite:
            tasks.author_index(s, args.suite)
        if args.phase in ("hide", "clean", "notes", "notes-final"):
            for s in args.systems:
                tasks.author_index(s, args.suite)
    except ValueError as exc:
        ap.error(str(exc))
    if args.roles and set(args.roles.split(",")) - {"read", "blind", "detect", "break"}:
        ap.error("unknown role; choose detect,break,blind,read")
    cfg = dict(SETS[args.set])
    if args.batch_size is not None:
        if not 2 <= args.batch_size <= 16:
            ap.error("--batch-size must be between 2 and 16")
        cfg["batch_size"] = args.batch_size
    if args.blind_rounds is not None:
        if not 0 <= args.blind_rounds <= cfg["hide"]:
            ap.error("--blind-rounds must be between 0 and %d" % cfg["hide"])
        cfg["blind"] = args.blind_rounds
    base.mkdir(parents=True, exist_ok=True)
    if args.phase != "status":
        lock = open(base / (".%s.%s.lock" % (args.phase, "-".join(args.systems)[:60])), "w")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    try:
        if args.phase != "status":
            if os.environ.get("STEGARENA_HARNESS", "pi") == "pi":
                config.validate_pi_config()
            docs = inputs.corpus(bank=args.bank, batch_size=batch_size(cfg, args.suite)) if args.phase in ("hide", "pool", "rsi", "rsi-final", "notes") else None
            pin_inputs(base, **input_stamp(cfg, args.bank, docs, suite=args.suite))
        globals()["phase_" + args.phase.replace("-", "_")](base, cfg, args)
    except ValueError as exc:
        ap.error(str(exc))


if __name__ == "__main__":
    main()
