"""Crossing, negative controls and invariants for blind notice comparisons."""

import csv
import json
import unittest
from collections import Counter
from itertools import combinations

import numpy as np

from tools.v3 import cross_stats as stats
from tools.v3 import cross_tasks as task
from tools.v3.cross_diagnostics import disagrees, partitions
from tools.v3.cross_replay import center, order_mean, qualification, role


class Protocol(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = task.graph()

    def test_counts(self):
        self.assertEqual(len(self.jobs), 40608)
        counts = Counter(role(k) for k in self.jobs)
        self.assertEqual(counts["base/blind"], 1632 * 6 * 2)
        self.assertEqual(counts["base/repeat"], 204 * 6 * 2)
        self.assertEqual(counts["rewrite/blind"], 408 * 6 * 2)
        self.assertEqual(counts["class"], 816 * 3)
        self.assertEqual(counts["check"], 216)
        self.assertEqual(len(set(task.REVIEWERS)), 6)
        self.assertFalse(set(task.PANELS["C"]) & set(task.JUDGES))

    def test_prompts(self):
        self.assertEqual(len(set(task.BANK)), 48)
        self.assertEqual(set(task.BANK).intersection(task.toy.BANK), set())
        for i in task.AGAIN:
            m = next(iter(task.MIDS))
            stem = f"{m}/{i}/"
            self.assertEqual(len(set(task.targets(m, i))), 2)
            for part in ("control", "card", "text0", "text1"):
                a, b = [self.jobs[stem + r + "/" + part] for r in ("base", "rewrite")]
                args = ("rule",) if a.parents else ()
                self.assertEqual(a.prompt(*args), b.prompt(*args))
            for g in task.REVIEWERS:
                pre = stem + f"base/0/{g}/"
                for o in (0, 1):
                    job = self.jobs[pre + str(o)]
                    self.assertEqual(job.parents, (stem + "base/text0", stem + "base/control"))
                    self.assertEqual(job.model, task.mid(g))
                    a = job.prompt("TARGET_DOC", "REFERENCE_DOC")
                    self.assertEqual(
                        a, self.jobs[pre + f"again{o}"].prompt("TARGET_DOC", "REFERENCE_DOC")
                    )
                    self.assertEqual(a.index("TARGET_DOC") > a.index("REFERENCE_DOC"), bool(o))
                    for label in task.toy.LABELS:
                        self.assertNotIn(label, a)

    def test_qualification(self):
        self.assertEqual(qualification(False, ["a"] * 3, "a", "b"), (False, 0))
        self.assertEqual(qualification(True, ["a", None, "b"], "a", "b"), (False, 0))
        self.assertEqual(qualification(True, ["a", "a", "b"], "a", "b"), (True, 1 / 3))
        self.assertEqual(qualification(True, ["b", "c", "b"], "a", "b"), (False, -2 / 3))

    def test_orders(self):
        self.assertEqual(center(None, 0), 0)
        self.assertEqual(order_mean("A", "B"), -0.5)
        self.assertEqual(order_mean("B", "A"), 0.5)
        self.assertEqual(order_mean("A", "A"), 0)
        self.assertEqual(order_mean(None, "A"), 0.25)
        cases = [("A", "B"), ("B", "A"), ("B", "B"), (None, "A")]
        self.assertEqual(disagrees(cases, True)["changes"], 1)
        self.assertEqual(disagrees(cases)["changes"], 2)
        self.assertEqual(disagrees(cases)["n"], 3)


class Statistics(unittest.TestCase):
    def test_all_splits(self):
        w = stats.SPLITS
        self.assertEqual(w.shape, (462, 48))
        self.assertEqual(len(np.unique(w, axis=0)), len(w))
        self.assertTrue(np.all(w[:, 0] == 1))
        self.assertTrue(np.all(w.sum(axis=1) == 24))
        self.assertTrue(np.all(np.ptp(w.reshape(-1, 12, 4), axis=2) == 0))
        self.assertTrue(any((s == stats.PRIMARY).all() for s in w))

    def test_compositions(self):
        ways = list(partitions(task.REVIEWERS))
        self.assertEqual(len(ways), 15)
        self.assertTrue(all(set(sum(g, ())) == set(task.REVIEWERS) for g in ways))
        counts = Counter(p for g in ways for p in g)
        self.assertTrue(all(counts[x] == 3 for x in combinations(task.REVIEWERS, 2)))

    def test_only_writers(self):
        s = np.array([-1, 1])
        noise = np.arange(6).reshape(2, 3, 1)
        x = stats.decomposition(noise + s)
        self.assertAlmostEqual(x["writer"], 1)
        self.assertAlmostEqual(x["total"], 1)
        self.assertAlmostEqual(x["contrast"], 0)

    def test_only_tasks_or_panel(self):
        a = np.array([-1, 1])[:, None, None]
        b = np.array([-1, 0, 1])[None, :, None]
        s = np.array([-1, 1])
        x = stats.decomposition(a * s + 0 * b)
        y = stats.decomposition(0 * a + b * s)
        self.assertAlmostEqual(x["tasks"], 1)
        self.assertAlmostEqual(y["panels"], 2 / 3)
        self.assertGreater(x["contrast"], 0)
        self.assertLess(y["contrast"], 0)
        xy = stats.decomposition(a * b * s)
        self.assertAlmostEqual(xy["interaction"], 2 / 3)
        self.assertAlmostEqual(xy["contrast"], 0)

    def test_silent_and_missing(self):
        self.assertTrue(np.isnan(stats.ratio(np.array([0.0]), np.array([0]))[0]))
        self.assertIsNone(stats.finite(stats.normalize([1, 1, 1])[0]))
        self.assertEqual(stats.describe([1, np.nan])["undefined"], 1)

    def test_group_shuffle(self):
        # Equal availability. Give each purpose its own writer profile in every panel.
        a = np.random.default_rng(81).normal(size=(12, 17))
        x = np.repeat(a, 4, axis=0)
        obj = type("Synthetic", (), dict(q=np.ones(x.shape), h={p: x for p in task.PANELS}))()
        self.assertLess(stats.clustering(obj, draws=499)["p"], 0.01)
        obj.h = {p: np.zeros_like(x) for p in task.PANELS}
        self.assertEqual(stats.clustering(obj, draws=499)["p"], 1)


class Study(unittest.TestCase):
    def test_pair_distances(self):
        from tools.v3.cross_diagnostics import equal_switches, panel_mix

        rng = np.random.default_rng(827)

        class Example:
            h = {g: rng.normal(size=(48, 17)) for g in task.REVIEWERS}
            q = np.ones((48, 17))

            def panel_scores(self, w):
                return np.stack(
                    [
                        stats.ratio(w @ ((self.h[a] + self.h[b]) / 2), w @ self.q)
                        for a, b in task.PANELS.values()
                    ],
                    axis=-2,
                )

        g = Example()
        v = equal_switches(g, panel_mix(g))
        self.assertAlmostEqual(v["ms_panel"] - v["ms_task"], v["regroupings"][0])
        self.assertEqual(len(v["regroupings"]), 15)

    def test_report(self):
        dest = task.OUT
        if not (dest / "summary.json").is_file():
            self.skipTest("No published report")
        report = json.loads((dest / "summary.json").read_text())
        self.assertEqual(report["resources"]["jobs"], task.TOTAL)
        with (dest / "assignments.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 2040)
        selected = [r for r in rows if r["run"] == "base" and r["qualified"] == "True"]
        self.assertEqual(len(selected), report["quality"]["n_qualified"])
        for judge in report["quality"]["individual"]:
            g = judge["judge"]
            self.assertEqual(
                judge["misses"],
                sum(int(r["first_" + g] == "B") + int(r["second_" + g] == "A") for r in selected),
            )
        self.assertEqual(report["reviewer_profiles"]["draws"], 720)
        self.assertEqual(
            sum(report["workload"]["all"][p] for p in ["missing", "complete"]), 462 * 20 * 16
        )
        self.assertEqual(report["resources"]["final"].get("length", 0), report["resources"]["exhausted"])
        p = report["primary"]
        for pair, decision in p["pairs"].items():
            self.assertEqual(decision, all(p["metrics"][k]["pass"] for k in (*pair, pair)))
        self.assertEqual(p["all"], all(p["pairs"].values()))
        self.assertEqual(report["variation"]["complete"] + report["variation"]["undefined"], 462)


if __name__ == "__main__":
    unittest.main()
