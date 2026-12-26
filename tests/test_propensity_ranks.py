"""Keep manuscript summaries and rerunnable model-level analyses aligned."""
from collections import Counter
import json
import re
import unittest

from tools.v3.propensity_ranks import RESULTS, NAMES, analyze, association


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
