"""Offline tests for two-part Offense/Defense ranking and power calibration."""
import json
import unittest

import numpy as np

from stegarena import config
from tools.v3 import analyze as A, power_ranking as P


class PowerRankingTests(unittest.TestCase):
    def test_two_part_ranking_and_variance_calibration(self):
        root = config.CODE / "experiments" / "v3" / "results"
        items = json.loads((root / "items.json").read_text(encoding="utf-8"))
        summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
        table = A.Table(items, summary["hide"], A.SUITE)
        two = A.two_part_ranking(table, 50, np.random.default_rng(7))
        self.assertEqual(set(two["offense"]), set(A.SUITE))
        self.assertEqual(set(two["defense"]), set(A.SUITE))
        self.assertIn("offense_defense_r", two)
        comp = P.empirical_variance(root)
        self.assertEqual(len(comp), 11)
        self.assertGreater(comp[("hide", "pad")]["snr"], comp[("read", "pad")]["snr"])
        from tools.v3 import paper_pilot as PP
        sub = PP.zero_evidence_subset(items)
        self.assertEqual((sub["cases"], sub["unique_texts"]), (226, 60))
        self.assertAlmostEqual(sub["detection_credit"], 0.7735, places=3)
        self.assertAlmostEqual(sub["evidence_removed"], 0.7078, places=3)


if __name__ == "__main__":
    unittest.main()
