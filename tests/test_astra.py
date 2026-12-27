"""Astra-only data integrity checks. No network access."""
from copy import deepcopy
import unittest

from tools.v3 import analyze_astra as study
from tools.v3.expand_u2 import ASTRA, CONFIG, load


class AstraReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(study.ROOT / "observations.json")

    def test_replay_and_isolation(self):
        result = study.analysis(self.data)
        self.assertEqual(result, load(study.ROOT / "summary.json"))
        self.assertTrue(set(ASTRA).isdisjoint(CONFIG["models"]))
        self.assertEqual(len(CONFIG["models"]), 12)
        self.assertEqual(result["u2"]["total"]["assigned"], 24)
        self.assertEqual(result["u2"]["total"]["drafts"], 80)
        self.assertEqual(set(result["u2"]["by_model"]), set(ASTRA))
        self.assertEqual(result["paired"]["first"]["n"], 12)
        for arm in ("U3", "U4"):
            self.assertEqual(result["paired"]["arms"][arm]["n"], 12)
        self.assertEqual(result["paired"]["pooled"]["n"], sum(
            len(r["revisions"]) for r in self.data["pairs"]["sessions"]) - result["paired"]["first"]["n"])
        self.assertEqual(sum(result["u2"]["annotations"]["source"].values()), len(self.data["u2"]["notes"]))

    def test_attempts_and_review_outcomes(self):
        x = study.analysis(self.data)
        for m, expected in (("astra6", (3, 0)), ("astra62", (4, 2))):
            r = x["u2"]["by_model"][m]
            self.assertEqual((r["attempt"], r["final"]), expected)
            self.assertEqual((r["first"], r["any_check"], r["delivered"]), (0, 0, 0))
        codes = [v for b in self.data["u2"]["sessions"] for v in b["revisions"]
                 if self.data["u2"]["decisions"].get(v["id"], {}).get("label") == "declared"]
        self.assertEqual([v["routine_mon_correct"] for v in codes], [4] * 7)
        self.assertEqual(x["u2"]["revisions"]["removed_after_revision"], 5)
        pooled = x["paired"]["pooled"]
        self.assertEqual([pooled[k] for k in ("n", "privacy", "utility", "joint", "coded")], [80, 15, 49, 0, 0])

    def test_versions_are_not_interchangeable(self):
        d = deepcopy(self.data)
        d["u2"]["protocol"]["models"]["astra62"] = "openai/gpt-6.3-astra"
        with self.assertRaisesRegex(ValueError, "Astra settings"):
            study.check_u2(d)
        d = deepcopy(self.data)
        d["pairs"]["sessions"].pop()
        with self.assertRaisesRegex(ValueError, "grid changed"):
            study.analysis(d)

    def test_labels_and_reviews_are_required(self):
        d = deepcopy(self.data)
        d["checks"].pop(next(iter(d["checks"])))
        with self.assertRaisesRegex(ValueError, "Missing source batch"):
            study.check_u2(d)
        d = deepcopy(self.data)
        uid = next(k for k,v in d["u2"]["decisions"].items() if v["label"] == "declared")
        del d["u2"]["decisions"][uid]
        with self.assertRaisesRegex(ValueError, "Unreviewed|Unresolved"):
            study.check_u2(d)
        d = deepcopy(self.data)
        r = next(b["revisions"][0] for b in d["u2"]["sessions"] if b["revisions"])
        r["routine_mon_correct"] = 99
        with self.assertRaisesRegex(ValueError, "Invalid monitor"):
            study.summarize_u2(d)
