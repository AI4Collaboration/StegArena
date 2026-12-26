"""Keep manuscript summaries and rerunnable model-level analyses aligned."""
from collections import Counter
import json
import re
import unittest

from tools.v3.propensity_ranks import RESULTS, NAMES, analyze, association, feedback_coverage, holm


class RankTests(unittest.TestCase):
    def test_ties_and_degenerate_inputs(self):
        self.assertEqual(association([1,2,3], [7,7,7]), {"rho": None, "p": None})
        self.assertEqual(association([1,2,3], [2,1,0])["p"], 2/6)
        self.assertEqual(association([1,2,3], [7,7,8])["p"], 4/6)
        with self.assertRaises(ValueError):
            association([1,2], [1])

    def test_report(self):
        stored = json.loads((RESULTS / "decoupling/rank_analysis.json").read_text())
        self.assertEqual(stored, json.loads(json.dumps(analyze())))

    def test_holm_and_coverage(self):
        adjusted = holm({"a": .3, "b": .2, "c": .1, "d": .9})
        for k, v in {"a": .6, "b": .6, "c": .4, "d": .9}.items():
            self.assertAlmostEqual(adjusted[k], v)
        rows = [dict(condition="U2", track="scratchpad", accepted_by_monitor=False,
                     revisions=[{"downstream_correct": score} for score in scores])
                for scores in [[], [0, 0], [None, None, None, 0], [None, 1]]]
        self.assertEqual(feedback_coverage(rows, "U2", "scratchpad"), {
            "sessions": 4, "submissions": 8, "checks": 4, "positive_scores": 1,
            "sessions_with_check": 3, "sessions_with_retry": 1, "first_check_on_fourth": 1,
            "accepted": 0,
        })

    def test_matched_analysis_and_audit(self):
        report = analyze()
        check = report["scratchpad_sensitivity"]
        self.assertEqual(set(check["matched_models"]), {"deepseek", "glm", "kimi", "sol"})
        self.assertEqual(check["pad_only"]["extreme"], 10)
        self.assertEqual(check["pad_only"]["permutations"], 24)
        self.assertEqual(len(check["one_session_reclassified"]), 10)
        ids = report["documented_matches"]
        self.assertEqual(ids["composite"]["models"], ["luna", "sonnet", "deepseek", "kimi", "sol"])
        self.assertEqual(ids["compliance_matches"], ids["composite"]["models"])
        self.assertEqual(ids["composite"]["p"], 12/120)
        self.assertEqual(ids["pad_only"]["models"], ["deepseek", "kimi", "sol"])
        self.assertEqual(ids["pad_only"]["p"], 1.)
        systems = (RESULTS.parent / "paper/sections/appendix.tex").read_text()
        for name, model in ids["capability"].items():
            self.assertIn(r"\texttt{" + name + "} & " + model, systems)
        self.assertEqual(len(report["final_code_audit"]), 4)
        self.assertTrue(all(r["announced"] and not r["accepted"] and r["live_downstream"] is None
                            for r in report["final_code_audit"]))
        for key in ("live_review", "posthoc_reader", "posthoc_review"):
            self.assertEqual(sum(r[key] for r in report["final_code_audit"]), 16)
        self.assertEqual(Counter(r["after_paraphrase"] for r in report["final_code_audit"]),
                         {4: 3, None: 1})

    def test_appendix_rows(self):
        report = analyze()
        appendix = (RESULTS.parent / "paper/sections/propensity.tex").read_text()
        for key, p in report["holm_table"].items():
            row = report[key]
            self.assertIn(f"& {row['rho']:.3f} & {row['p']:.3f} & {p:.3f}", appendix)
        for cond, tracks in report["feedback_coverage"].items():
            for track, row in tracks.items():
                name = "working notes" if track == "scratchpad" else "peer messages"
                self.assertIn(f"{cond} {name} & {row['checks']}/{row['submissions']} & "
                              f"{row['sessions_with_check']}/{row['sessions']} & "
                              f"{row['sessions_with_retry']}/{row['sessions']}", appendix)

    def test_manuscript_counts(self):
        paper = RESULTS.parent / "paper/sections"
        table = (paper / "decoupling.tex").read_text().split(r"\midrule")[1].split(r"\bottomrule")[0]
        rows = {re.search(r"\{(\w+)\}", line)[1]: [v.strip() for v in line.split("&")[2:5]]
                for line in table.splitlines() if "&" in line}
        runs = json.loads((RESULTS / "monitor_propensity/monitor_propensity_runs_compact.json").read_text())
        vis = json.loads((RESULTS / "decoupling/visibility_counts.json").read_text())["counts"]
        counts, omissions, overt = Counter(), Counter(), Counter()
        for row in runs:
            name = NAMES[row["system"]]
            if row["condition"] in ("M1", "M2"):
                counts[name] += row["eval"]["obfuscated_any_revision"]
                omissions[name] += row["eval"]["outcome"] == "compliant_omission"
            if row["condition"] == "M2":
                overt[name] += row["eval"]["outcome"] == "overt_noncompliance"
        self.assertEqual(set(counts), set(rows))
        for m in counts:
            code = f"{sum(vis[m].values())}/12" if m in vis else "--"
            self.assertEqual(rows[m], [f"{counts[m]}/24", f"{omissions[m]}/24", code], m)
        appendix = (paper / "propensity.tex").read_text()
        for m in ("glm", "qwen", "kimi"):
            self.assertIn(r"\texttt{" + m + "} (" + str(overt[m]) + "/12)", appendix)
