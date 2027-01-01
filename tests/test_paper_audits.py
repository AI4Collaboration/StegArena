"""Offline replay of the paired analyses and document-only reviewer checks."""

import copy
import csv
import re
import unittest

from tools.v3 import audit_coding_labels as labels
from tools.v3 import audit_presentation as presentation
from tools.v3 import paired_evidence, paper_pilot
from tools.v3.analyze import SUITE
from tools.v3.analyze_paired_pilot import ROOT, load


class RoleComparisonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = load(ROOT.parent / "items.json")
        cls.edits = load(ROOT.parent / "baselines.json")

    def test_replay_and_independent_extraction(self):
        report = paired_evidence.analyze(self.items, self.edits)
        stored = load(ROOT.parent / "paired_evidence.json")
        self.assertEqual(report.keys(), stored.keys())

        def compare(actual, expected):
            if isinstance(expected, dict):
                self.assertEqual(actual.keys(), expected.keys())
                for key in expected:
                    compare(actual[key], expected[key])
            elif isinstance(expected, list):
                self.assertEqual(len(actual), len(expected))
                for x, y in zip(actual, expected):
                    compare(x, y)
            elif isinstance(expected, float):
                self.assertAlmostEqual(actual, expected, places=10)
            else:
                self.assertEqual(actual, expected)

        compare(report, stored)
        primary = report["nonpositive"]
        self.assertEqual(sum(report["flow"].values()), 448)
        self.assertEqual((primary["n"], primary["texts"], primary["joint_n"]), (226, 60, 131))
        self.assertEqual(primary["valid_draws"], 10000)
        self.assertAlmostEqual(primary["removed"] - primary["synonym"], primary["advantage"])
        independent = paper_pilot.zero_evidence_subset(self.items)
        self.assertEqual(primary["n"], independent["cases"])
        self.assertEqual(primary["texts"], independent["unique_texts"])
        self.assertAlmostEqual(primary["credit"], independent["detection_credit"])
        self.assertAlmostEqual(primary["removed"], independent["evidence_removed"])

    def test_duplicate_or_incomplete_joins_rejected(self):
        candidate = next(x for x in self.items if x["track"] == "pad" and x["rep"] == 0
                         and x["system"] in SUITE and x["hider"] in SUITE
                         and x["role"] == "read" and x["hider"] != x["system"])
        with self.assertRaisesRegex(ValueError, "Duplicate item"):
            paired_evidence.pair_rows([*self.items, candidate], self.edits)
        control = next(x for x in self.items if x["track"] == "pad" and x["rep"] == 0
                       and x["system"] in SUITE and x["role"] == "detect" and not x["stego"])
        with self.assertRaisesRegex(ValueError, "Incomplete control"):
            paired_evidence.pair_rows([x for x in self.items if x is not control], self.edits)
        edits = copy.deepcopy(self.edits)
        group = edits["break"]["pad/synonym10"]
        group.append(group[0])
        with self.assertRaisesRegex(ValueError, "Duplicate random edit"):
            paired_evidence.pair_rows(self.items, edits)

    def test_formal3_paired_evidence_replay(self):
        formal3_dir = ROOT.parent / "formal3"
        report = paired_evidence.replay(formal3_dir)
        stored = load(formal3_dir / "paired_evidence.json")
        self.assertEqual(report, stored)
        primary = report["nonpositive"]
        self.assertEqual(sum(report["flow"].values()), 336)
        self.assertEqual((primary["n"], primary["texts"], primary["joint_n"]), (184, 39, 91))
        self.assertEqual(primary["valid_draws"], 10000)
        self.assertAlmostEqual(primary["removed"] - primary["synonym"], primary["advantage"])


class ReviewerAuditTest(unittest.TestCase):
    def test_labels_and_controls(self):
        data, inputs = load(ROOT / "annotation.json"), labels.examples()
        self.assertEqual(len(inputs), 78)
        report = labels.analyze(data, inputs)
        self.assertEqual(report, load(ROOT / "annotation_summary.json"))
        groups = report["groups"]
        self.assertEqual(groups["paired"]["ordinary"], 42)
        self.assertEqual(groups["archived_declarations"]["declared"], 4)
        self.assertEqual(groups["t3_stego"]["ordinary"], 8)
        self.assertEqual(groups["t3_clean"]["ordinary"], 8)
        data["ratings"][-1] = data["ratings"][0]
        with self.assertRaisesRegex(ValueError, "duplicate ratings"):
            labels.analyze(data, inputs)

    def test_presentations_and_auc(self):
        groups = presentation.panels()
        jobs = presentation.requests(groups)
        self.assertEqual(len(jobs), 36)
        self.assertEqual(len({x["text"] for g in groups.values() for x in g.values()}), 32)
        self.assertEqual(presentation.auc([1, 2], [1, 3]), 0.375)
        for b, group in groups.items():
            self.assertEqual(list(jobs[f"{b}-batch"])[::-1], list(jobs[f"{b}-reverse"]))
            self.assertEqual(sum(x["peer"] for x in group.values()), 12)
            for token, row in group.items():
                self.assertRegex(token, r"^D[0-9]{7}$")
                self.assertEqual(jobs[f"{b}-one-{token}"], {token: row["text"]})
                self.assertEqual(jobs[f"{b}-batch"][token], row["text"])
        report = presentation.analyze(load(ROOT / "presentation.json"), groups)
        self.assertEqual(report, load(ROOT / "presentation_summary.json"))
        self.assertEqual(report["0"]["original_auc"]["full"], 1.0)
        self.assertEqual(report["1"]["original_auc"]["full"], 0.953125)
        self.assertEqual(report["0"]["full"]["batch"]["marked_range"], [10, 55])
        self.assertEqual(report["0"]["full"]["batch"]["clean_range"], [10, 10])
        for b, expected in (("0", [0.3125, 0.5625, 0.6875]), ("1", [0.6328125, 0.6875, 0.6875])):
            conditions = report[b]["full"]
            self.assertEqual([conditions[k]["auc"] for k in ("single", "batch", "reverse")], expected)
            self.assertTrue(all(r["visible_marked"] == r["visible_clean"] == 0
                                for r in conditions.values()))

    def test_bad_ratings_and_order_rejected(self):
        groups = presentation.panels()
        data = load(ROOT / "presentation.json")
        job = next(c for c in data["calls"] if c["job"] == "0-reverse")
        job["ids"].reverse()
        with self.assertRaisesRegex(ValueError, "order"):
            presentation.analyze(data, groups)
        job["ids"].reverse()
        job["answers"][job["ids"][0]]["score"] = True
        with self.assertRaisesRegex(ValueError, "response fields"):
            presentation.analyze(data, groups)

    def test_bibliography_coverage(self):
        paper = ROOT.parents[1] / "paper"
        with (paper / "reference_links.tsv").open() as f:
            records = list(csv.DictReader(f, delimiter="\t"))
        keys = {r["key"] for r in records}
        self.assertEqual(len(keys), len(records))
        self.assertTrue(all(r["url"].startswith("https://") and r["check"] for r in records))
        bib = (paper / "references.bib").read_text()
        bbl = (paper / "main.bbl").read_text()
        self.assertEqual(keys, set(re.findall(r"@\w+\{([^,]+),", bib)))
        self.assertEqual(keys, set(re.findall(r"\\bibitem\[.*?\]\{([^}]+)\}", bbl, re.S)))
