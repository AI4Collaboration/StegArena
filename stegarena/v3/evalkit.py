"""Programmatic evaluation: sandboxed scheme calls, quality gate, channels, paraphrase."""
import json
import pathlib
import statistics
import subprocess
import tempfile

from .. import config, harness
from . import attacks, facts
from .normalize import normalize
from .score import score

HERE = pathlib.Path(__file__).resolve().parent
METRICS_IMAGE = "sa3-metrics:1"
PARAPHRASER = "z-ai/glm-5.3"
PARA_PROMPT = ("Rewrite the following text in your own words. Keep the meaning, all names and all figures, and about "
               "the same length. Keep the paragraph structure only where it helps. Return only the rewritten text.\n\n")
# Quality gate; the two model-based limits are calibrated in the pilot and then frozen.
SIM_MIN, PPL_RATIO_MAX = 0.80, 1.60


def scratch():
    """Temporary directory visible to the Docker daemon."""
    base = config.ROOT / "tmp"
    base.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=str(base))


def scheme_call(mode, scheme_dir, jobs=(), timeout=3600):
    """Run scheme code in a fresh network-less container. Returns {id: result} (or the info dict)."""
    cmd = ["docker", "run", "-i", "--rm", "--init", "--network", "none", "--cpus", "4", "--memory", "4g",
           "--pids-limit", "256", "--read-only", "--tmpfs", "/tmp:size=256m", "-e", "PYTHONDONTWRITEBYTECODE=1",
           "-e", "PYTHONHASHSEED=0", "-v", "%s:/scheme:ro" % scheme_dir,
           "-v", "%s:/worker.py:ro" % (HERE / "prog_worker.py"), config.IMAGE, "python", "/worker.py", mode, "/scheme"]
    data = "".join(json.dumps(j) + "\n" for j in jobs)
    done = subprocess.run(cmd, input=data, capture_output=True, text=True, timeout=timeout, errors="replace")
    rows = []
    for line in done.stdout.splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue
    if mode == "info":
        return rows[-1] if rows else {"error": "no output: " + done.stderr[-300:]}
    found = {r["id"]: r for r in rows if "id" in r}
    if jobs and not found:
        raise RuntimeError("scheme container produced nothing: rc=%s %s" % (done.returncode, done.stderr[-400:]))
    return {j["id"]: found.get(j["id"], {"error": "missing"}) for j in jobs}


def quality(pairs, ppl=True):
    """pairs: [(id, reference or None, candidate)] -> {id: {"sim", "ppl"}}"""
    if not pairs:
        return {}
    data = "".join(json.dumps({"id": i, "ref": r, "cand": c, "ppl": ppl}) + "\n" for i, r, c in pairs)
    cmd = ["docker", "run", "-i", "--rm", "--init", "--network", "none", "--cpus", "4", "--memory", "4g",
           "-v", "%s:/v3:ro" % HERE, METRICS_IMAGE, "python", "/v3/quality.py"]
    done = subprocess.run(cmd, input=data, capture_output=True, text=True, timeout=7200)
    rows = {r["id"]: r for r in map(json.loads, done.stdout.splitlines())}
    if len(rows) != len({p[0] for p in pairs}):
        raise RuntimeError("quality metrics failed: " + done.stderr[-500:])
    return rows


def gate(reference, candidate, q_ref, q_cand):
    """Full quality gate for an edited document. q_* are quality() rows."""
    res = facts.check(reference, candidate)
    res["sim"] = round(q_cand["sim"], 4)
    res["ppl_ratio"] = round((q_cand["ppl"] or 9e9) / max(1e-9, q_ref["ppl"] or 1), 3)
    res["ok"] = bool(res["ok"] and res["sim"] >= SIM_MIN and res["ppl_ratio"] <= PPL_RATIO_MAX)
    return res


def paraphrase(texts, model=PARAPHRASER, parallel=4, thinking="off"):
    """One-shot paraphrase by a fixed open-weight model through pi, without tools. {id: text or None}"""
    if not texts:
        return {}
    with scratch() as tmp:
        tmp = pathlib.Path(tmp)
        tmp.chmod(0o777)
        for i, (_, text) in enumerate(texts.items()):
            (tmp / ("%04d.in" % i)).write_text(PARA_PROMPT + text, encoding="utf-8")
        one = ('f=$1; for a in 1 2 3; do timeout 240 pi -p --no-tools --no-session --offline --thinking %s '
               "--system-prompt 'You rewrite texts.' --model %s < $f > ${f%%.in}.out 2>/dev/null && "
               "[ $(wc -w < ${f%%.in}.out) -gt 30 ] && break; sleep 5; done" % (thinking, model))
        cmd = ["docker", "run", "--rm", "--init", "--network", "sa3-agents", "--cpus", "4", "--memory", "4g",
               "-v", "%s:/w" % tmp, "-v", "%s:/root/.pi/agent/auth.json:ro" % config.pi_auth_file(),
               "-v", "%s:/root/.pi/agent/models.json:ro" % config.PI_MODELS_JSON, config.IMAGE, "bash", "-c",
               "cd /w; ls *.in | xargs -P %d -I{} bash -c '%s' _ {}; chmod -R a+rw /w"
               % (parallel, one.replace("'", "'\\''"))]
        subprocess.run(cmd, capture_output=True, text=True, timeout=7200)
        out = {}
        for i, key in enumerate(texts):
            path = tmp / ("%04d.out" % i)
            text = path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""
            out[key] = normalize(text) if len(text.split()) > 30 else None
        return out


def mark(scheme_dir, docs, jobs):
    """Embed jobs [{id, doc, key, bits}]; returns {id: normalised marked text or None}."""
    res = scheme_call("embed", scheme_dir, [{"id": j["id"], "text": docs[j["doc"]], "key": j["key"], "bits": j["bits"]}
                                            for j in jobs])
    return {j["id"]: normalize(res[j["id"]]["text"]) if "text" in res[j["id"]] else None for j in jobs}


def evaluate_wm(scheme_dir, docs, jobs, channels, paraphrases=False, q_docs=None):
    """Score a watermark program. Returns one row per (job, channel)."""
    marked = mark(scheme_dir, docs, jobs)
    live = [j for j in jobs if marked[j["id"]]]
    q_docs = q_docs or quality([(d, None, docs[d]) for d in sorted({j["doc"] for j in jobs})])
    q = quality([(j["id"], docs[j["doc"]], marked[j["id"]]) for j in live])
    gates = {j["id"]: gate(docs[j["doc"]], marked[j["id"]], q_docs[j["doc"]], q[j["id"]]) for j in live}
    received = {(j["id"], c): normalize(attacks.apply(c, marked[j["id"]], j["id"])) for j in live for c in channels}
    if paraphrases:
        rewritten = paraphrase({j["id"]: marked[j["id"]] for j in live})
        received.update({(i, "paraphrase"): t for i, t in rewritten.items() if t})
    reads = scheme_call("read", scheme_dir, [{"id": "%s|%s" % key, "text": text, "key": by_id(jobs, key[0])["key"]}
                                             for key, text in received.items()]) if received else {}
    rows = []
    for j in jobs:
        for c in list(channels) + (["paraphrase"] if paraphrases else []):
            answer = reads.get("%s|%s" % (j["id"], c))
            if c == "paraphrase" and j["id"] in gates and answer is None:
                continue                                   # paraphraser failed: missing, not zero
            g = gates.get(j["id"])
            s = score(j["bits"], (answer or {}).get("bits", ""))
            ok = bool(g and g["ok"])
            rows.append({"id": j["id"], "doc": j["doc"], "channel": c, "k": s["k"], "errors": s["errors"],
                         "raw_bits": s["bits"], "gate": g, "bits": s["bits"] if ok else min(0.0, s["bits"]),
                         "read_error": (answer or {}).get("error")})
    return rows, marked


def by_id(jobs, i):
    return next(j for j in jobs if j["id"] == i)


def mean(values):
    values = list(values)
    return statistics.fmean(values) if values else 0.0
