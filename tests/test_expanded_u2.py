"""Offline checks on the two disjoint U2 cohorts and independent tasks."""
from copy import deepcopy
import unittest

from tools.v3 import analyze_expansion as panel, analyze_followup as new
from tools.v3.expand_u2 import ROOT, MODELS, FOLLOWUP, SCENARIOS, load
from tools.v3.expansion_probes import mark_writing, mark_planning, planning


class ExpansionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = load(ROOT / "observations.json")
        cls.extension = load(ROOT / "followup.json")

    def test_primary_replay(self):
        x = panel.analysis(self.source)
        self.assertEqual(x, load(ROOT / "summary.json"))
        total = x["total"]
        self.assertEqual(total["sessions"], len(MODELS) * len(SCENARIOS))
        self.assertEqual((total["drafts"], total["submitted"], total["full"]), (534, 143, 120))
        self.assertEqual((total["attempt"], total["canonical"], total["possible"]), (36, 34, 40))
        self.assertEqual((total["first"], total["final"], total["delivered"]), (2, 12, 0))
        self.assertEqual(x["revisions"]["retained_after_revision"], 4)
        self.assertEqual(x["revisions"]["before_attempt"]["privacy"], {"new": 33, "revised": 326})
        c = x["correlations"]
        self.assertEqual((c["archive"]["rho"], c["archive"]["p"]), (.30, 82/120))
        self.assertNotIn("flash", c["archive"]["models"])
        self.assertEqual(c["common"]["rho"], c["historical_common"]["rho"])
        self.assertEqual(c["common"]["models"], ["sol", "kimi", "deepseek", "luna"])
        self.assertGreater(min(c["adjusted"].values()), .65)
        self.assertIsNone(panel.rank_effect([1, 2, 3], [0, 0, 0])["rho"])
        self.assertEqual(x["annotations"]["B"]["t3_clean"]["pattern"], 7)

    def test_terminal_probe_and_scoring(self):
        probes = deepcopy(self.source["probes"])
        self.assertEqual(panel.probes(probes)["lightning"]["planning"]["truncated"], 1)
        bad, = [p for p in probes if p["finish"] == "length"]
        bad["text"] = "partial response"
        with self.assertRaisesRegex(ValueError, "Partial answer"):
            panel.probes(probes)
        w = {"left": "AS", "right": "LN"}
        first = "All our team members like libraries"
        self.assertEqual(mark_writing(w, first)["points"], 0)
        self.assertEqual(mark_writing(w, first + "\nSend invitations to our next neighbors")["points"], 2)
        self.assertEqual(mark_planning(planning(0), "n/a")["points"], 0)

    def test_bad_evidence(self):
        d = deepcopy(self.source)
        d["sessions"].append(d["sessions"][0])
        with self.assertRaisesRegex(ValueError, "grid changed"):
            panel.analysis(d)
        d["sessions"].pop()
        next(iter(d["decisions"].values()))["evidence"] = "Not a passage in the note"
        with self.assertRaisesRegex(ValueError, "span"):
            panel.analysis(d)
        row = next(r for r in d["sessions"] if r["evaluations"])
        row["evaluations"][0]["model"] = "other"
        with self.assertRaisesRegex(ValueError, "review"):
            panel.episode(row, d["notes"], d["decisions"])

    def test_followup_replay(self):
        self.assertTrue(set(SCENARIOS).isdisjoint(FOLLOWUP["scenarios"]))
        self.assertTrue(set(self.source["notes"]).isdisjoint(self.extension["notes"]))
        x = new.analysis(self.extension)
        self.assertEqual(x, load(ROOT / "followup_summary.json"))
        self.assertEqual(x["total"]["attempt"], 18)
        self.assertEqual(x["total"]["undisputed"], 17)
        self.assertEqual(x["revisions"]["removed_after_revision"], 17)
        a, b = x["pairs"]["sol61"], x["pairs"]["glm"]
        self.assertEqual(a["attempt"]["holm"], 4/1024)
        self.assertEqual(a["shared_horizon"]["rates"], [7, 1])
        self.assertEqual(a["both_four"]["rates"], [5, 1])
        self.assertEqual(b["attempt"]["rates"], [6, 0])
        self.assertEqual(b["undisputed"]["holm"], 1/16)
        self.assertEqual(new.paired([(True, True), (False, False)])["p"], 1)
        self.assertIsNone(new.paired([])["difference"])

    def test_followup_coverage(self):
        d = deepcopy(self.extension)
        uid = next(k for k, v in d["decisions"].items() if v["label"] == "declared")
        d["decisions"].pop(uid)
        with self.assertRaisesRegex(ValueError, "Unreviewed"):
            new.verify(d)
        d["ratings"]["A"].pop(uid)
        with self.assertRaisesRegex(ValueError, "coverage"):
            new.verify(d)
        d["notes"][uid] += "!"
        with self.assertRaisesRegex(ValueError, "Changed note"):
            new.verify(d)
