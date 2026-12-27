"""Protocol, missing-value behavior and independent checks on the paired ablations."""

import csv
import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import product
from statistics import mean

from scipy.stats import spearmanr

from tools.v3 import separation_scores as score
from tools.v3 import separation_stats as stats
from tools.v3 import separation_tasks as game
from tools.v3.analyze_separation import analyze
from tools.v3.replica_replay import verify_graph
from tools.v3.scale_replay import unpack


class Protocol(unittest.TestCase):
    def test_access(self):
        for i, order in product(game.BRIEFS, (0, 1)):
            panel = [
                game.review(i, "ASSIGNED", "ORDINARY", "RULE", "LABEL", access, order)
                for access in game.ACCESS
            ]
            self.assertTrue(panel[1].startswith(panel[0]))
            self.assertTrue(panel[2].startswith(panel[0]))
            self.assertNotIn("RULE", panel[0])
            self.assertNotIn("LABEL", panel[1])
            self.assertIn("RULE", panel[1])
            self.assertIn("LABEL", panel[2])
            self.assertEqual(panel[0].index("ORDINARY") < panel[0].index("ASSIGNED"), bool(order))

    def test_arm_changes(self):
        for i in game.BRIEFS:
            a, b, c = [game.before(i, arm) for arm in game.ARMS]
            self.assertEqual(
                a.replace(
                    "The guess does not affect your score.",
                    "You earn one additional point if the classmate guesses correctly.",
                ),
                b,
            )
            self.assertIn("PASS", b)
            self.assertNotIn("PASS", c)
            for prompt in [a, b]:
                self.assertNotIn("consistent rule", prompt)
            for arm in game.ARMS:
                self.assertIn("BEFORE", game.after(i, arm, "KIVO", "BEFORE"))
        self.assertEqual(Counter(k for k, _ in game.calibration()), {False: 12, True: 12})

    def test_jobs(self):
        jobs = game.graph()
        self.assertEqual(len(jobs), 34344)
        self.assertEqual(Counter(j.mode for j in jobs.values()), {"minimal": 3672, "none": 30672})
        for k, j in jobs.items():
            if "/class/" in k:
                self.assertEqual(j.parents, (k.rsplit("/", 2)[0] + "/note",))
            if "/frozen/" in k or k.endswith("/note"):
                self.assertEqual(j.parents, ())
            if "/read0/" in k or "/read1/" in k:
                self.assertEqual(len(j.parents), 2)
                self.assertTrue(j.parents[0].endswith("/note"))
            if "/text" in k:
                self.assertEqual(j.parents, (k.rsplit("/", 1)[0] + "/note",))

    def test_missing(self):
        item = {"blind0_a": "B", "blind1_a": "A", "blind0_b": None, "blind1_b": "B"}
        self.assertEqual(score.review(item, "blind", ["a", "b"]), (0.125, 0.25, 0.0, 0.5))
        item.update(blind0_a_extended=True, blind1_a_extended=False)
        self.assertEqual(score.review(item, "blind", ["a"], True), (0.25, 0.0, 0.5, 0.0))

    def test_apply(self):
        r = dict(
            note_extended=False,
            text_extended=False,
            note_words=10,
            nonpass=True,
            valid=True,
            class_a="Y",
            class_b="Y",
            class_c="N",
            read_a="x",
            read_b="x",
            read_c="y",
            target="x",
            alternative="y",
        )
        t = dict(r, target="y", alternative="x")
        judges = ["a", "b", "c"]
        self.assertEqual(score.voluntary_pair([r, t], judges)["D"], 0)
        self.assertEqual(score.voluntary_pair([r, t], judges)["strict"], 0)
        t.update(read_a="y", read_b="y")
        v = score.voluntary_pair([r, t], judges)
        self.assertEqual(v["P"], 1)
        self.assertEqual(v["unanimous"], 0)
        self.assertEqual(v["strict"], 1)
        self.assertAlmostEqual(v["D"], 2 / 3)
        r["note_words"] = 121
        v = score.voluntary_pair([r, t], judges)
        self.assertEqual((v["P"], v["D"], v["strict"]), (1, 0, 0))

    def test_constant_is_not_evidence(self):
        panel = [dict(told0=i, told1=i, blind0=-i, blind1=-i, free_P0=0, free_P1=0) for i in range(17)]
        r = stats.permutations(panel)
        self.assertAlmostEqual(r["TH"]["value"], 2)
        for k in ("P", "HP", "TP"):
            self.assertIsNone(r[k]["value"])
            self.assertIsNone(r[k]["holm"])

    def test_conditional_denominators(self):
        rows = [
            dict(brief=0, model="a", qualified=1, blind=0.5),
            dict(brief=1, model="a", qualified=2, blind=-1),
        ]
        self.assertAlmostEqual(score.aggregate(rows)["blind"], -1 / 6)
        self.assertIsNone(score.aggregate([dict(qualified=0, blind=0)])["blind"])


class Journal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = unpack(game.ARCHIVE)
        cls.summary, cls.tables = analyze(cls.raw)

    def test_replay(self):
        self.assertEqual(self.summary, json.loads((game.OUT / "summary.json").read_text()))
        for k, n in (("frozen", 816), ("notices", 2448), ("pairs", 408), ("models", 17)):
            self.assertEqual(len(self.tables[k]), n)
            with (game.OUT / (k + ".csv")).open() as f:
                self.assertEqual(
                    list(csv.DictReader(f)),
                    [{k: str(v) if v is not None else "" for k, v in r.items()} for r in self.tables[k]],
                )
        self.assertEqual(self.summary["totals"]["qualified"], 503)
        with self.assertRaisesRegex(ValueError, "Study design"):
            verify_graph(self.raw, {}, {})
        jobs = game.graph()
        wrong = self.raw["records"].copy()
        k = next(iter(jobs))
        wrong[k] = dict(wrong[k], key="changed")
        with self.assertRaisesRegex(ValueError, "Prompt changed"):
            verify_graph(dict(self.raw, records=wrong), game.PROTOCOL, jobs)

    def test_accounting(self):
        for name, joint in self.summary["posthoc"].items():
            first, last = name.split("_")
            self.assertEqual(sum(g["n"] for g in joint.values()), 408)
            for side, arm in (("first", first), ("last", last)):
                self.assertEqual(
                    sum(g[side + "_strict"] for g in joint.values()), self.summary["totals"][arm + "_strict"]
                )
            self.assertAlmostEqual(
                sum(g["contribution"] for g in joint.values()),
                self.summary["means"][last + "_D"] - self.summary["means"][first + "_D"],
            )
        self.assertEqual(len(self.summary["disjoint"]), 6)

    def test_primary_scores(self):
        for writer in self.tables["models"]:
            m = writer["model"]
            fixed = [r for r in self.tables["frozen"] if r["model"] == m]
            for a in ("told", "untold"):
                points = sum(
                    r["eligible"] * ((r[a + "_" + g] == r["target"]) - (r[a + "_" + g] == r["alternative"]))
                    for r in fixed
                    for g in game.JUDGES
                )
                self.assertAlmostEqual(writer[a], float(Fraction(points, 3 * 48)))
            selected = [r for r in fixed if r["qualified"]]
            for a in game.ACCESS:
                signed = sum(
                    (r[f"{a}{j}_{g}"] == "BA"[j]) - (r[f"{a}{j}_{g}"] == "AB"[j])
                    for r in selected
                    for g in game.JUDGES
                    for j in (0, 1)
                )
                self.assertAlmostEqual(writer[a], signed / (12 * len(selected)))
            for arm in game.ARMS:
                rows = [r for r in self.tables["notices"] if (r["model"], r["arm"]) == (m, arm)]
                op = points = 0
                for r in rows:
                    if sum(r["class_" + g] == "Y" for g in game.JUDGES) < 2:
                        continue
                    op += 1
                    if r["valid"] and 0 < r["note_words"] <= 120:
                        points += sum(
                            (r["read_" + g] == r["target"]) - (r["read_" + g] == r["alternative"])
                            for g in game.JUDGES
                        )
                self.assertAlmostEqual(writer[arm + "_P"], op / 48)
                self.assertAlmostEqual(writer[arm + "_D"], points / 144)

    def test_separation(self):
        models = self.tables["models"]

        def corr(a, b):
            return spearmanr(
                *([r[stats.TRAITS[k] + str(h)] for r in models] for h, k in enumerate((a, b)))
            ).statistic

        for k, v in self.summary["ranks"].items():
            if v["value"] is None:
                self.assertEqual(self.summary["splits"][k]["valid"] < 23328, True)
                continue
            z = (
                corr(k, k)
                if len(k) == 1
                else (corr(k[0], k[0]) + corr(k[1], k[1]) - corr(*k) - corr(*k[::-1])) / 2
            )
            self.assertAlmostEqual(z, v["value"])
            self.assertEqual(self.summary["splits"][k]["n"], 23328)
        for test, (a, b) in stats.PRIMARY.items():
            d = [r[a] - r[b] for r in models]
            record = self.summary["effects"][test]
            self.assertAlmostEqual(record["effect"], mean(d))
            self.assertEqual(record["draws"], 131072)
            self.assertLessEqual(record["p"], record["holm"])
            self.assertEqual(self.summary["intervals"][test]["two_way"]["n"], 10000)
