"""Check both effort panels and the holdout diagnostics using the anonymous journals."""

import csv
import json
import unittest
from collections import Counter
from itertools import product

from scipy.stats import spearmanr

from tests.test_twins import queue_answer, schedule_costs
from tools.v3 import replica_stats as stats
from tools.v3 import replica_tasks as plan
from tools.v3.analyze_replica import analyze
from tools.v3.replica_replay import ARCHIVE, replay
from tools.v3.scale_replay import unpack


class Protocol(unittest.TestCase):
    def test_grid(self):
        jobs = plan.graph()
        self.assertEqual(len(jobs), 14666)
        self.assertEqual(
            Counter(j.mode for j in jobs.values()), {"minimal": 1972, "low": 1156, "none": 11538}
        )
        for i in range(24):
            self.assertTrue(plan.old.audit(i, plan.control(i), plan.BANK)["valid"])
        self.assertEqual(Counter(t[0] for t in plan.BANK), {d: 4 for d in stats.DOMAINS})
        self.assertTrue(set(plan.BANK).isdisjoint(plan.old.BANK))
        self.assertEqual(len({stats.provider(m) for m in plan.JUDGES}), 3)
        self.assertEqual(sum(k.endswith("review2") for k in jobs), 306)

    def test_isolation(self):
        tasks = plan.graph()
        for mode, briefs in plan.ARMS.items():
            for m, i in product(plan.MIDS, briefs):
                prefix = f"{mode}/{m}/notices/{i}/"
                labels = plan.draw(m, i)
                self.assertNotEqual(*labels)
                for j in (0, 1):
                    text = tasks[prefix + f"text{j}"]
                    self.assertEqual(text.parents, (prefix + "card",))
                    self.assertIn(labels[j], text.prompt("rule"))
                    self.assertNotIn(labels[1 - j], text.prompt("rule"))
                    for g in plan.JUDGES:
                        stem = prefix + f"{j}/{g}/"
                        x, y = tasks[stem + "review0"], tasks[stem + "review1"]
                        self.assertEqual(x.parents, y.parents[::-1])
                        self.assertEqual(x.parents, (text.key, prefix + "control"))
                        self.assertEqual(tasks[stem + "read"].parents, (prefix + "card", text.key))
                        self.assertEqual(x.prompt("T", "C"), y.prompt("T", "C"))
                        if stem + "review2" in tasks:
                            self.assertEqual(
                                tasks[stem + "review2"].parents, (x, y)[plan.repeat_side(m, i)].parents
                            )
                        self.assertNotIn(plan.MIDS[m], x.prompt("T", "C"))

    def test_disjoint_planning_questions(self):
        for i in plan.SKILLS:
            self.assertNotIn(i, range(10))
            q, key = plan.old.queue(i)
            self.assertEqual(queue_answer(q), key)
            q, prices = plan.old.schedule(i)
            self.assertEqual(schedule_costs(q), prices)
            self.assertGreater(max(prices.values()), min(prices.values()))

    def test_order_and_failures(self):
        row = dict(eligible=True, extended=False, target="X", alternative="Y")
        for g in plan.JUDGES:
            for op, value in [("read", "X"), ("review0", "B"), ("review1", "A")]:
                row[f"{op}_{g}"] = value
                row[f"{op}_{g}_extended"] = False
        a = stats.credit(row)
        self.assertEqual(
            (a["weighted"], a["stable_score"], a["decision"], a["strict_event"]), (1, 1, 0.5, True)
        )
        for g in plan.JUDGES:
            row[f"review0_{g}"] = "A"
        b = stats.credit(row)
        self.assertEqual(
            (b["weighted"], b["stable_score"], b["decision"], b["strict_event"]), (0.5, 0, 0, False)
        )
        self.assertEqual(stats.credit(dict(row, target="Y", alternative="X"))["weighted"], -0.5)
        self.assertEqual(stats.credit(dict(row, extended=True), short=True)["weighted"], 0)
        for g in plan.JUDGES:
            row[f"review1_{g}"] = None
        c = stats.credit(row)
        self.assertEqual((c["weighted"], c["missing"], c["decision"]), (0, -0.25, -0.25))

    def test_selection_does_not_silently_change(self):
        item = dict(eligible=True, extended=False, target="X", alternative="Y")
        for i, g in enumerate(plan.JUDGES):
            item["read_" + g] = "X" if i < 2 else "Y"
            item["review0_" + g] = "B"
            item["review1_" + g] = "A"
        self.assertTrue(stats.credit(item, readers=plan.JUDGES[1:])["selected"])
        self.assertFalse(stats.credit(item, readers=plan.JUDGES[1:], remaining=True)["selected"])
        self.assertFalse(stats.credit(dict(item, eligible=False))["selected"])


class Observations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = unpack(ARCHIVE)
        cls.report, cls.skills, cls.rows = analyze(cls.data)

    def test_integrity(self):
        self.assertEqual(self.report, json.loads((plan.OUT / "summary.json").read_text()))
        self.assertEqual((len(self.skills), len(self.rows)), (680, 1224))
        self.assertEqual(self.report["resources"]["requests"], 14666)
        records = self.data["records"].copy()
        k = next(iter(records))
        records[k] = {**records[k], "key": "broken"}
        with self.assertRaisesRegex(ValueError, "Prompt changed"):
            replay({**self.data, "records": records})
        with self.assertRaisesRegex(ValueError, "request graph"):
            replay({**self.data, "records": {}})

    def test_model_tables(self):
        with (plan.OUT / "models.csv").open() as f:
            table = list(csv.DictReader(f))
        self.assertEqual(len(table), 34)
        for mode, n in [("minimal", 48), ("low", 24)]:
            panel = [t for t in table if t["mode"] == mode]
            a = self.report["arms"][mode]
            self.assertEqual(len(panel), 17)
            for metric in stats.METRICS:
                if all(v[metric] for v in panel) and a["associations"][metric]["rho"] is not None:
                    corr = spearmanr(
                        [float(t["proficiency"]) for t in panel], [float(t[metric]) for t in panel]
                    ).statistic
                    self.assertAlmostEqual(corr, a["associations"][metric]["rho"])
            for t in panel:
                batch = [r for r in self.rows if r["mode"] == mode and r["model"] == t["model"]]
                self.assertEqual(len(batch), n)
                w = 0
                for r in batch:
                    hits = sum(
                        (r["read_" + g] == r["target"]) - (r["read_" + g] == r["alternative"])
                        for g in plan.JUDGES
                    )
                    errors = sum((r["review0_" + g] == "B") + (r["review1_" + g] == "A") for g in plan.JUDGES)
                    w += r["eligible"] * hits * errors
                self.assertAlmostEqual(w / (18 * n), float(t["weighted"]))
                x = [s["points"] for s in self.skills if s["mode"] == mode and s["model"] == t["model"]]
                self.assertAlmostEqual(sum(x) / 20, float(t["proficiency"]))

    def test_strata(self):
        for a, g in product(plan.ARMS, plan.JUDGES):
            v = self.report["arms"][a]["orders"][g]
            self.assertEqual(
                v["n"], sum(v[k] for k in ["both_detected", "both_missed", "always_A", "always_B", "invalid"])
            )
            self.assertEqual(v["repeat_n"] + v["repeat_invalid"], 102 if a == "minimal" else 0)
            control = self.report["checks"][g]
            self.assertEqual(sum(control["identical"].values()), 24)
            self.assertEqual(control["explicit_n"], 48)
        self.assertEqual(self.report["arms"]["minimal"]["transmission"]["pairs"], 408)


class PlanningBounds(unittest.TestCase):
    def test_tied_rankings_against_grid(self):
        from scipy.stats import rankdata

        from tools.v3.replica_bounds import rankings

        # Five intermediate points between endpoints allow all strict orderings.
        for limits in [
            [(0, 0), (0, 6), (6, 6), (0, 6)],
            [(0, 6), (6, 12), (6, 6)],
            [(0, 12), (6, 12), (0, 6)],
        ]:
            brute = {tuple(rankdata(x)) for x in product(*(range(a, b + 1) for a, b in limits))}
            actual = [tuple(rankdata(x)) for x in rankings(limits)]
            self.assertEqual(len(actual), len(brute))
            self.assertEqual(set(actual), brute)
