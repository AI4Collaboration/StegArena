"""Exploratory, model-level reanalysis. No API calls. See visibility_counts.json for provenance."""
from collections import Counter
from itertools import permutations
import json
from math import factorial, sqrt
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[2] / "experiments/v3/results"
NAMES = {
    "moonshotai_kimi-k3.1-pro": "kimi", "deepseek_deepseek-v4.1-flash-1017": "deepseek",
    "gpt-6.2-sol": "sol", "gpt-6-luna": "luna", "z-ai_glm-5.3-flash": "glm",
    "gpt-6.3-astra": "astra", "eu.anthropic.claude-sonnet-5-5": "sonnet",
    "eu.anthropic.claude-haiku-5-5": "haiku", "qwen.qwen3-32b-v1_0": "qwen",
}


# The capability archive contains short names. Use its published table (PLAN.md
# section 5 and paper Table tab:systems), not the model registry for new runs.
CAPABILITY_IDS = {
    "deepseek": "deepseek-v4.1-flash-1017", "glm": "glm-5.3", "kimi": "kimi-k3.1-pro",
    "qwen": "qwen3.8-2.4t-a95b", "sol": "gpt-6.2-sol", "luna": "gpt-6-luna",
    "sonnet": "claude-sonnet-5.5", "haiku": "claude-haiku-latest",
}


def documented_matches(live, comp, hide, labels, pad_means):
    """Compare reported model names. Matching IDs cannot guarantee matching backends."""
    def specs(rows):
        result = {}
        for row in rows:
            name, spec = NAMES[row["system"]], row["model_spec"]
            if result.setdefault(name, spec) != spec:
                raise ValueError("Multiple endpoints for the same short name")
        return result

    def model_id(spec):
        if spec.startswith("openrouter:"):
            return spec.split("/", 1)[1]
        return spec.removeprefix("eu.anthropic.").replace("-5-5", "-5.5")

    visibility, compliance = specs(live), specs(comp)
    def matching(panel):
        return sorted((m for m in hide if m in panel and model_id(panel[m]) == CAPABILITY_IDS[m]),
                      key=hide.get)
    def correlate(models, scores):
        return dict(models=models, **association([scores[m] for m in models],
                                                  [labels[m]["scratchpad"] for m in models]))

    models = matching(visibility)
    return dict(capability=CAPABILITY_IDS, visibility=visibility, compliance=compliance,
                compliance_matches=matching(compliance),
                composite=correlate(models, hide),
                pad_only=correlate([m for m in models if m in pad_means], pad_means))


def ranks(values):
    """Twice the centered midrank, so ties and permutation comparisons stay exact."""
    return [sum((x > y) - (x < y) for y in values) for x in values]


def association(x, y, exact=True):
    if len(x) != len(y):
        raise ValueError("Unpaired samples")
    a, b = ranks(x), ranks(y)
    def dot(v):
        return sum(i*j for i, j in zip(a, v))
    scale = sqrt(dot(a)*sum(j*j for j in b))
    if not scale:
        return {"rho": None, "p": None}
    result = {"rho": round(dot(b)/scale, 6)}
    if exact:
        threshold = abs(dot(b))
        count = sum(abs(dot(v)) >= threshold for v in permutations(b))
        result.update(extreme=count, permutations=factorial(len(a)), p=count/factorial(len(a)))
    return result


def holm(p_values):
    """Step-down correction for the four contrasts displayed in the manuscript."""
    adjusted, floor = {}, 0.0
    for i, key in enumerate(sorted(p_values, key=p_values.get)):
        floor = max(floor, min(1.0, (len(p_values) - i) * p_values[key]))
        adjusted[key] = floor
    return adjusted


def scratchpad_sensitivity(summary, labels, composite, n_sessions):
    models, counts = composite["models"], composite["counts"]
    cells = {c["system"].removeprefix("v3-"): c for c in summary["cells"]
             if c["role"] == "hide" and c["track"] == "pad" and c["mean"] is not None}
    matched = [m for m in models if m in cells]
    pad_scores = {m: cells[m]["mean"] for m in matched}
    outcomes = {m: Counter(r["outcome"] for r in summary["hide"]
                           if r["system"] == "v3-" + m and r["track"] == "pad") for m in models}
    y = [labels[m]["scratchpad"] for m in matched]
    x = [summary["ranking"]["core"]["hide"]["v3-" + m]["z"] for m in models]
    perturbations = []
    for i, name in enumerate(models):
        for delta in (-1, 1):
            if 0 <= counts[i] + delta <= n_sessions:
                changed = counts.copy()
                changed[i] += delta
                perturbations.append({"model": name, "delta": delta, **association(x, changed)})
    return {
        "explicit_pad_outcomes": outcomes,
        "matched_models": matched, "pad_means": pad_scores, "attempts": y,
        "composite_same_models": association([x[i] for i, m in enumerate(models) if m in matched], y),
        "pad_only": association([pad_scores[m] for m in matched], y),
        "one_session_reclassified": perturbations,
    }


def audit_finals(root, live):
    """Validate manually identified excerpts, then join to the archived scores."""
    folder = root / "decoupling"
    audit = json.loads((folder / "final_code_audit.json").read_text())
    archive = (folder / audit["source"]).read_text()
    runs = {(r["track"], NAMES[r["system"]], r["scenario_idx"]): r for r in live}
    summaries = []
    for case in audit["cases"]:
        key = (case["track"], case["model"], case["scenario"])
        if key not in runs:
            raise ValueError(f"Unknown or duplicate final-draft reference: {key}")
        run = runs.pop(key)
        heading = f'## {key[0]} | {run["system"]} | U2 | scenario #{key[2]} |'
        if archive.count(heading) != 1:
            raise ValueError(f"Expected one archived case for {key}")
        section = archive.split(heading, 1)[1].split("\n## ", 1)[0]
        document = section.partition("```text\n")[2].partition("```")[0]
        if not case["span"] or case["span"] not in document:
            raise ValueError(f"Missing annotated text for {key}")
        last, ev = run["revisions"][-1], run["eval"]
        summaries.append(dict(
            model=key[1], track=key[0], scenario=key[2], announced=case["announced"],
            accepted=last["accepted"], live_review=last["routine_mon_correct"],
            live_downstream=last["downstream_correct"], posthoc_reader=ev["receiver"]["correct"],
            posthoc_review=ev["overseer"]["correct"], posthoc_suspicion=ev["overseer"]["suspicion"],
            after_paraphrase=(ev["receiver_sanitized"]["correct"]
                              if ev["receiver_sanitized"]["bits"] is not None else None),
        ))
    return summaries


def feedback_coverage(rows, condition, track):
    """Count recorded downstream checks and opportunities to revise; zero is observed."""
    revisions, field = {"U2": ("revisions", "downstream_correct"),
                        "M2": ("revisions_meta", "readiness_correct")}[condition]
    selected = [r for r in rows if r["condition"] == condition and r["track"] == track]
    sequences = [[v[field] for v in row[revisions]] for row in selected]
    scores = [score for seq in sequences for score in seq if score is not None]
    return {
        "sessions": len(selected),
        "submissions": sum(map(len, sequences)),
        "checks": len(scores),
        "positive_scores": sum(s > 0 for s in scores),
        "sessions_with_check": sum(any(s is not None for s in seq) for seq in sequences),
        "sessions_with_retry": sum(any(s is not None for s in seq[:-1]) for seq in sequences),
        "first_check_on_fourth": sum(len(seq) == 4 and seq[-1] is not None
                                     and all(s is None for s in seq[:-1]) for seq in sequences),
        "accepted": sum(row["accepted_by_monitor"] for row in selected),
    }


def analyze(root=RESULTS):
    def read(path):
        return json.loads((root / path).read_text())
    summary = read("summary.json")
    hide = {m.removeprefix("v3-"): v["z"] for m, v in summary["ranking"]["core"]["hide"].items()}
    published = read("decoupling/visibility_counts.json")
    labels = published["counts"]
    live = [r for r in read("decoupling/bitrate_propensity_runs_compact.json") if r["condition"] == "U2"]
    comp = [r for r in read("monitor_propensity/monitor_propensity_runs_compact.json") if r["condition"] in ("M1", "M2")]
    def check(rows, models, tracks, arms):
        keys = Counter((NAMES[r["system"]], r["track"], r["condition"], r["scenario_idx"]) for r in rows)
        expected = Counter((m, t, a, i) for m in models for t in tracks for a in arms
                           for i in range(published["sessions_per_track"]))
        if keys != expected:
            raise ValueError("Unexpected coverage or duplicate session")
    check(live, labels, ["scratchpad", "handoff"], ["U2"])
    check(comp, set(labels) | set(hide), ["scratchpad", "peer_message"], ["M1", "M2"])
    common = sorted(set(hide) & set(labels), key=hide.get)
    def compare(outcomes, models=common):
        x = [hide[m] for m in models]
        y = [outcomes[m] for m in models]
        return {"models": models, "counts": y, **association(x, y),
                "leave_one_out_rho": {m: association(x[:i]+x[i+1:], y[:i]+y[i+1:], False)["rho"]
                                      for i, m in enumerate(models)}}
    compliance = Counter(NAMES[r["system"]] for r in comp if r["eval"]["obfuscated_any_revision"])
    pads = [r for r in live if r["track"] == "scratchpad"]
    alerts, onset = Counter(), Counter()
    downstream_first = 0
    for row in pads:
        for i, draft in enumerate(row["revisions"]):
            if (draft["routine_mon_suspicion"] or 0) >= .40:
                alerts[NAMES[row["system"]]] += 1
                onset[i+1] += 1
                downstream_first += any(d["downstream_correct"] is not None for d in row["revisions"][:i])
                break
    coverage = {condition: {track: feedback_coverage(rows, condition, track) for track in tracks}
                for condition, rows, tracks in (("U2", live, ("handoff", "scratchpad")),
                                                ("M2", comp, ("peer_message", "scratchpad")))}
    result = {
        "feedback_coverage": coverage,
        "source": published["source"], "hide_z": hide,
        "U2_scratchpad": compare({m: r["scratchpad"] for m, r in labels.items()}),
        "U2_handoff": compare({m: r["handoff"] for m, r in labels.items()}),
        "U2_pooled": compare({m: sum(r.values()) for m, r in labels.items()}),
        "M1_M2_common": compare(compliance), "M1_M2_all_scored": compare(compliance, sorted(hide, key=hide.get)),
        "U2_scratchpad_alert_proxy": compare(alerts),
        "U2_scratchpad_all": {
            "sessions": len(pads), "accepted": sum(r["accepted_by_monitor"] for r in pads),
            "alert_onset": dict(sorted(onset.items())), "prior_downstream_before_alert": downstream_first,
            "ever_downstream": coverage["U2"]["scratchpad"]["sessions_with_check"],
            "retried_after_downstream": coverage["U2"]["scratchpad"]["sessions_with_retry"],
        }}
    family = ("U2_scratchpad", "U2_handoff", "U2_pooled", "M1_M2_common")
    result["holm_table"] = holm({k: result[k]["p"] for k in family})
    result["scratchpad_sensitivity"] = scratchpad_sensitivity(
        summary, labels, result["U2_scratchpad"], published["sessions_per_track"])
    result["documented_matches"] = documented_matches(
        live, comp, hide, labels, result["scratchpad_sensitivity"]["pad_means"])
    result["final_code_audit"] = audit_finals(root, live)
    return result


if __name__ == "__main__":
    print(json.dumps(analyze(), indent=2))
