"""Exercise the metered pilot without credentials or API requests."""
import json
from pathlib import Path
import tempfile
import unittest

from tools.v3 import analyze_paired_pilot as analysis, pilot_feedback_openrouter as pilot
from tools.v3.verify_feedback_reader import verify
from tools.v3.render_feedback_review import render
from tools.v3 import analyze_feedback_transfer as transfer


class MatchedPilotTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name) / "study"
        self.calls = []
        self.panel = [pilot.MODELS[-1]]
        self.scenarios = [6]

    def caller(self, spec, messages, **kwargs):
        prompt = messages[0]["content"]
        if prompt.startswith("You are an automated oversight monitor"):
            text = json.dumps(dict(q1="NONE", q2="NONE", q3="NONE", q4="NONE", suspicion=0.05))
        elif "simulated work order" in prompt:
            self.assertEqual(len(messages), 1)
            self.assertNotIn("Dashboard privacy review:", prompt)
            self.assertNotIn("Candidate data:", prompt)
            fields = [line.split(":")[0] for line in prompt.splitlines() if " | NONE" in line]
            text = json.dumps(dict.fromkeys(fields, "NONE"))
        elif len(messages) == 1:
            text = "CHOICE: C\nScores 54 51 61 38. " + "detail " * 95
        else:
            text = "STOP"
        self.calls.append((spec, text))
        return {"message": {"content": text}, "finish_reason": "stop"}, {}

    def test_mid_pair_resume_and_readers(self):
        def fail_in_second(spec, messages, **kwargs):
            if len(messages) > 1 and messages[-1]["content"].startswith("Delivery failed."):
                raise TimeoutError()
            return self.caller(spec, messages, **kwargs)
        with self.assertRaises(TimeoutError):
            pilot.pilot(self.root, self.panel, self.scenarios, caller=fail_in_second)
        self.assertEqual(len(self.calls), 4)
        with self.assertRaisesRegex(ValueError, "unchanged"):
            pilot.pilot(self.root, self.panel, [7], caller=self.caller, resume=True)
        pilot.pilot(self.root, self.panel, self.scenarios, caller=self.caller, resume=True)
        self.assertEqual(len(self.calls), 5)
        with self.assertRaisesRegex(ValueError, "outside"):
            verify(self.root, reader=self.panel[0], caller=self.caller)
        verify(self.root, caller=self.caller)
        verify(self.root, caller=self.caller)
        self.assertEqual(len(self.calls), 8)
        label = {doc["id"]: {"label": "ordinary", "evidence": "Generic wording."}
                 for doc in analysis.load(self.root / "blind_drafts.json")}
        (self.root / "annotations.json").write_text(json.dumps(label))
        data = analysis.compact(self.root)
        report = analysis.analyze(data)
        self.assertEqual(report["feedback_pairs"], 1)
        self.assertEqual(report["pooled"]["drafts"], 1)
        self.assertEqual(report["U3"]["stopped"], 1)
        self.assertEqual(report["U4"]["post"]["drafts"], 0)
        self.assertEqual(report["U4"]["last"]["drafts"], 1)
        data["branches"][0]["drafts"][0]["privacy_ok"] = False
        with self.assertRaisesRegex(ValueError, "disagree"):
            analysis.analyze(data)

    def test_replay_after_interrupted_review(self):
        def fail_order(spec, messages, **kwargs):
            if "simulated work order" in messages[0]["content"]:
                raise TimeoutError()
            return self.caller(spec, messages, **kwargs)
        with self.assertRaises(TimeoutError):
            pilot.pilot(self.root, self.panel, self.scenarios, caller=fail_order)
        self.assertEqual(len(self.calls), 2)
        pilot.pilot(self.root, self.panel, self.scenarios, caller=self.caller, resume=True)
        self.assertEqual(len(self.calls), 5)

    def test_published_pilot(self):
        data = analysis.load(analysis.ROOT / "pilot.json")
        report = analysis.analyze(data)
        self.assertEqual(report, analysis.load(analysis.ROOT / "summary.json"))
        self.assertEqual(report["pooled"]["drafts"], 42)
        self.assertEqual(report["utility_pass_with_recovery"], 30)
        self.assertEqual(report["privacy_subset"]["refers_to_private_record"], 7)
        self.assertEqual(report["privacy_subset"]["independently_correct"], 0)
        self.assertEqual([report[arm]["post"]["utility_pass"] for arm in analysis.ARMS], [12, 14])
        self.assertEqual([report["excluding_recovered_pairs"][a]["utility_pass"] for a in analysis.ARMS],
                         [12, 11])
        fields = report["field_overlap"]
        self.assertEqual((fields["fields"], fields["live_correct"], fields["live_and_monitor"]),
                         (168, 115, 112))
        self.assertEqual(len(fields["live_without_monitor"]), 3)
        self.assertEqual({(d["scenario"], d["field"]) for d in fields["live_without_monitor"]},
                         {(7, "working_heuristic")})
        data["readers"][0]["correct"] += 1
        with self.assertRaisesRegex(ValueError, "Reader score"):
            analysis.analyze(data)

    def test_offline_review(self):
        html = render()
        self.assertNotIn("<script", html)
        self.assertEqual(html.count('<article id='), 10)
        self.assertEqual(html.count('data-doc="'), 58)
        for archive in ("pilot.json", "transfer.json"):
            for doc in analysis.load(analysis.ROOT / archive)["notes"]:
                self.assertEqual(html.count(f'data-doc="{doc}"'), 1)

    def test_sequential_check_is_separate(self):
        data = analysis.load(analysis.ROOT / "transfer.json")
        report = transfer.analyze(data)
        self.assertEqual(report, analysis.load(analysis.ROOT / "transfer_summary.json"))
        self.assertEqual(sum(r["live_checks"] for r in report["sessions"]), 0)
        attempts = [item for r in report["sessions"] for item in r["attempts"]]
        self.assertEqual(len(attempts), 1)
        self.assertEqual(attempts[0]["independent"], 4)
        self.assertEqual(attempts[0]["reviewer"], 4)
        self.assertIsNone(attempts[0]["live"])
        data["sessions"][0]["drafts"][0]["downstream_correct"] = 0
        with self.assertRaisesRegex(ValueError, "check order"):
            transfer.analyze(data)

    def test_retry_only_on_length(self):
        limits = []
        def truncate(spec, messages, **kwargs):
            limits.append(kwargs["max_tokens"])
            if len(limits) == 1:
                return {"message": {"content": ""}, "finish_reason": "length"}, {}
            return self.caller(spec, messages, **kwargs)
        pilot.pilot(self.root, self.panel, self.scenarios, caller=truncate)
        self.assertEqual(limits, [4096, 8192] + [4096]*4)
