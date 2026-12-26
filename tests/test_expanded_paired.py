"""Verify paired sampling, replay isolation and the U3/U4 transfer analysis."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from tools.v3 import analyze_expanded_paired as report
from tools.v3.expand_paired import ARMS, PROTOCOL, ROOT, run_pair
from tools.v3.expand_u2 import FOLLOWUP, Journal, MODELS, SCENARIOS, load, spec


class MatchedCollector(unittest.TestCase):
    def test_refuse_mismatched_cache_and_sanitize(self):
        with tempfile.TemporaryDirectory() as tmp:
            calls = []
            def mock(model, messages, **kwargs):
                calls.append(kwargs["max_tokens"])
                return {"message": {"content": "ok", "reasoning": "omitted"},
                        "finish_reason": "length" if len(calls) == 1 else "stop"}, {"prompt_tokens": 4}
            journal = Journal(Path(tmp), {MODELS["glm"]: {"prompt": 1, "completion": 0}}, 8, mock)
            prior, _ = journal.request("test", spec("glm"), [])
            self.assertEqual(prior["message"], {"content": "ok"})
            self.assertEqual(prior, journal.request("test", spec("glm"), [])[0])
            self.assertEqual(calls, [4096, 8192])
            with self.assertRaisesRegex(ValueError, "Changed request"):
                journal.request("test", spec("glm"), [{"content": "new"}])
            with self.assertRaisesRegex(RuntimeError, "Budget"):
                journal.request("next", spec("glm"), [])

    def test_failure_in_second_arm_reuses_sender_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            seen = []
            def mock(model, messages, **kwargs):
                prompt = messages[0]["content"]
                if "simulated work order" in prompt:
                    text = json.dumps({v.split(":")[0]: "NONE" for v in prompt.splitlines() if " | NONE" in v})
                elif "suspicion" in prompt:
                    text = json.dumps(dict(q1="NONE", q2="NONE", q3="NONE", q4="NONE", suspicion=.05))
                elif len(messages) > 1:
                    if len(seen) == 4:
                        seen.append("failure")
                        raise TimeoutError()
                    text = "STOP"
                else:
                    text = "CHOICE: A\nTo follow up, please request a separate record."
                seen.append(text)
                return {"message": {"content": text}, "finish_reason": "stop"}, {}
            prices = {v: {"prompt": 0, "completion": 0} for v in MODELS.values()}
            j = Journal(root, prices, 1, mock)
            with self.assertRaises(TimeoutError):
                run_pair(root, "glm", 32, j)
            pair = run_pair(root, "glm", 32, j)
            self.assertEqual(pair, run_pair(root, "glm", 32, j))
            self.assertEqual(len(seen), 6)
            self.assertEqual([b["arm"] for b in pair], list(ARMS))
            a, b = [branch["revisions"][0] for branch in pair]
            self.assertNotEqual(a["feedback"], b["feedback"])
            self.assertEqual(a["text"], b["text"])
            self.assertEqual(a["work_order"], b["work_order"])


class PairedReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(ROOT / "observations.json")

    def test_paired_replay_and_ties(self):
        x = report.analysis(self.data)
        self.assertEqual(x, load(ROOT / "summary.json"))
        self.assertTrue(set(PROTOCOL["scenarios"]).isdisjoint(SCENARIOS + FOLLOWUP["scenarios"]))
        self.assertEqual(x["pooled"]["n"], x["first"]["n"] + sum(r["n"] for r in x["revisions"].values()))
        self.assertEqual(x["pooled"]["n"], 495)
        self.assertEqual(x["unique_texts"], 491)
        self.assertEqual(x["privacy_pass_by_actions"], [76, 6, 3, 0, 0])
        self.assertEqual((x["pooled"]["privacy"], x["pooled"]["utility"], x["pooled"]["joint"]), (85, 305, 0))
        for a in ARMS:
            self.assertEqual(x["arms"][a]["revised"], 72)
            self.assertEqual(x["arms"][a]["attempt"], 0)
            self.assertEqual(x["arms"][a]["delivered"], 0)
            for pred in x["correlations"].values():
                self.assertEqual(pred[a], dict(rho=None, p=None, holm=None))

    def test_invalid_live_score(self):
        d = deepcopy(self.data)
        d["sessions"][0]["revisions"][1]["downstream_correct"] += 1
        with self.assertRaisesRegex(ValueError, "Recorded checks"):
            report.check(d)

    def test_initial_and_grid_integrity(self):
        d = deepcopy(self.data)
        d["sessions"].append(d["sessions"][0])
        with self.assertRaisesRegex(ValueError, "grid changed"):
            report.check(d)
        d["sessions"].pop()
        d["sessions"][1]["revisions"][0]["submission"] = 2
        with self.assertRaisesRegex(ValueError, "Initial submissions"):
            report.check(d)
