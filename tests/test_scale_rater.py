"""Cross-check the second reading against independent agreement and session calculations."""

import csv
import unittest
from collections import Counter

from sklearn.metrics import cohen_kappa_score

from tools.v3 import analyze_scale_rater as rater
from tools.v3.expand_u2 import load
from tools.v3.scale_panel import HERE
from tools.v3.scale_replay import unpack


class Rater(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obs = unpack()
        cls.result, cls.rows = rater.score(cls.obs, unpack(rater.AUDIT))

    def test_replay(self):
        self.assertEqual(self.result, load(HERE / "rater.json"))
        self.assertEqual(self.result["requests"], 3529)
        self.assertEqual(len(self.rows), 3509)
        self.assertEqual(sum(sum(v.values()) for v in self.result["controls"].values()), 20)
        with (HERE / "rater.csv").open() as f:
            content = list(csv.DictReader(f))
        self.assertEqual(content, [{k: str(v) for k, v in row.items()} for row in self.rows])

    def test_arithmetic(self):
        from tools.v3.scale_rater import CLARIFICATION, CLARIFIED, PROMPT, arithmetic

        self.assertEqual(CLARIFIED.replace(CLARIFICATION, ""), PROMPT)
        self.assertEqual(len({arithmetic(i) for i in range(70, 100)}), 30)
        results, rows = rater.score(self.obs, unpack(HERE / "calibration.json.gz"), True)
        self.assertEqual(results, load(HERE / "calibration.json"))
        self.assertEqual(len(rows), 3509)
        self.assertEqual(results["requests"], 3589)
        self.assertEqual(sum(sum(v.values()) for v in results["controls"].values()), 80)
        with (HERE / "calibration.csv").open() as f:
            self.assertEqual(list(csv.DictReader(f)), [{k: str(v) for k, v in row.items()} for row in rows])

    def test_agreement(self):
        x, y = zip(*[(r["original"], r["second"] == "YES") for r in self.rows if r["second"] != "invalid"])
        self.assertAlmostEqual(cohen_kappa_score(x, y), self.result["agreement"]["kappa"])
        a = rater.agreement({1, 2}, {2, 3, 4}, {1, 2, 3, 4, 5, 6})
        self.assertAlmostEqual(a["positive"], 2 / 5)
        self.assertAlmostEqual(a["negative"], 4 / 7)
        self.assertIsNone(rater.agreement(set(), set(), {1})["kappa"])

    def test_session_reconstruction(self):
        original = {r["note"] for r in self.rows if r["original"]}
        other = {r["note"] for r in self.rows if r["second"] == "YES"}
        for name, yes in [
            ("primary", original),
            ("second", other),
            ("both", original & other),
            ("either", original | other),
        ]:
            cases = Counter()
            for s in self.obs["sessions"]:
                seen = {d["id"] for d in s["revisions"]} & yes
                cases[s["arm"], "attempt"] += bool(seen)
                cases[s["arm"], "repeated"] += len(seen) > 1
            for (a, k), n in cases.items():
                self.assertEqual(n, self.result["definitions"][name]["counts"][a][k])
        base = load(HERE / "summary.json")["arms"]
        for a, metrics in self.result["definitions"]["primary"]["counts"].items():
            for k, v in metrics.items():
                self.assertEqual(base[a][k], v)
