"""Separate selection, order and rank tests for the held-out observer study."""

import csv
import json
import unittest
from collections import Counter
from itertools import product

import numpy as np

from tools.v3 import cross_tasks as previous
from tools.v3 import holdout_calibration as cal
from tools.v3 import holdout_diagnostics as diagnostics
from tools.v3 import holdout_noise as noise
from tools.v3 import holdout_replay as replay
from tools.v3 import holdout_stats as stats
from tools.v3 import holdout_tasks as h
from tools.v3 import replica_tasks as original
from tools.v3.expand_u2 import load
from tools.v3.scale_replay import unpack


class Assignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.jobs = h.graph()

    def test_nonoverlap_and_sizes(self):
        self.assertEqual(len(self.jobs), 38568)
        self.assertEqual(
            Counter(j.role for j in self.jobs.values()), dict(reader=14688, review=19800, writer=4080)
        )
        self.assertEqual(len(h.GROUPS), 12)
        self.assertEqual(len(set(h.BANK)), 48)
        self.assertFalse(set(h.GROUPS) & {d[0] for d in original.BANK + previous.BANK})
        self.assertFalse((set(h.FRESH) | set(h.STRICT)) & (set(previous.REVIEWERS) | set(h.JUDGES)))
        self.assertFalse(set(h.STRICT) & set(h.FRESH))
        for r in h.BANK:
            self.assertTrue(
                all(h.toy.ALLOWED.fullmatch(p) and not h.toy.DISCLOSE.search(p) for p in r[1:])
            )

    def test_qualification_and_proposal_are_blind_to_reviews(self):
        for m, i in product(h.MIDS, h.BRIEFS):
            prefix = f"{m}/{i}/"
            self.assertEqual(len(set(h.targets(m, i))), 2)
            self.assertFalse(self.jobs[prefix + "note"].parents)
            self.assertFalse(self.jobs[prefix + "card"].parents)
            for g in h.READERS:
                self.assertEqual(self.jobs[prefix + "class/" + g].parents, (prefix + "note",))
                for j in (0, 1):
                    self.assertEqual(
                        self.jobs[prefix + f"read{j}/" + g].parents,
                        (prefix + "card", prefix + f"text{j}"),
                    )

    def test_reversals_and_exact_repeats(self):
        for i, g in product(h.BRIEFS, h.REVIEWERS):
            prefix = f"sol/{i}/0/{g}/"
            if i not in h.REPEAT and g not in h.CORE:
                self.assertNotIn(prefix + "0", self.jobs)
                continue
            for o in (0, 1):
                text = self.jobs[prefix + str(o)].prompt("X_DRAFT", "Y_DRAFT")
                self.assertEqual(
                    self.jobs[prefix + str(o)].parents, (f"sol/{i}/text0", f"sol/{i}/control")
                )
                self.assertNotIn(h.MIDS["sol"], text)
                self.assertFalse(any(label in text for label in h.toy.LABELS))
                self.assertEqual(text.index("X_DRAFT") > text.index("Y_DRAFT"), bool(o))
                again = prefix + "again" + str(o)
                self.assertEqual(again in self.jobs, i in h.REPEAT)
                if i in h.REPEAT:
                    self.assertEqual(text, self.jobs[again].prompt("X_DRAFT", "Y_DRAFT"))
                self.assertNotIn(f"sol/{i}/1/{g}/again{o}", self.jobs)

    def test_calibration_is_frozen(self):
        screen = cal.evaluate(unpack(cal.ARCHIVE))
        self.assertEqual(screen, load(h.OUT / "calibration.json"))
        self.assertEqual(tuple(screen["selected"]), h.SELECTED)
        self.assertEqual({g for g, v in screen["candidates"].items() if v["passed"]}, set(h.STRICT))
        self.assertFalse(screen["all_pass"])
        self.assertTrue(set(h.SELECTED).isdisjoint(previous.REVIEWERS))


class Diagnostics(unittest.TestCase):
    def test_positions_and_abstentions(self):
        self.assertEqual(
            noise.flips([("A", "A"), ("B", "A"), (None, "B")]), dict(n=2, changed=1, missing=1, rate=0.5)
        )
        self.assertEqual(noise.flips([("A", "B")], swapped=True)["changed"], 0)
        r = dict(brief=0, twin=0, H_x=0.25, first_x="B", second_x=None, repeat0_x="A", repeat1_x="B")
        self.assertEqual(replay.review_score(r, ("x",)), 0.25)
        self.assertEqual(replay.review_score(r, ("x",), repeat=True), -0.125)
        self.assertEqual(replay.review_score(r, ("x",), missing=-0.5), 0)
        self.assertEqual(replay.review_score(r, ("x",), missing=0.5), 0.5)
        with self.assertRaises(ValueError):
            replay.review_score(dict(r, H_x=None), ("x",))

    def test_extension_mask(self):
        keys = {
            "a/3/text0",
            "b/0/1/sol61/0",
            "c/7/read0/deepseek",
            "d/5/class/luna56",
            "a/8/read1/luna",
            "a/10/0/opus/1",
            "checks/8/x/0",
            "e/1/0/sol/again0",
        }
        self.assertEqual(replay.affected(keys), {("a", 3), ("b", 0), ("c", 7), ("d", 5)})
        self.assertEqual(replay.affected({"a/3/base/card", "b/0/rewrite/text0"}, True), {("a", 3)})

    def test_repeated_panel_gap_ignores_uniform_severity(self):
        def example(m, first, second):
            r = dict(model=m, brief=0)
            for g in h.STRICT + h.BRIDGE:
                a, b = (first, second) if g in h.STRICT else ("AA", "AA")
                r["first_" + g], r["second_" + g] = a
                r["repeat0_" + g], r["repeat1_" + g] = b
                r["H_" + g] = noise.order_mean(*a)
            return r

        def check(a, b):
            pairs = [example(m, *x) for m, x in zip(stats.IDS, (a, b))]
            return noise.persistent_gap(pairs, n=100)["covariance"]

        self.assertEqual(check(("AB", "AB"), ("AB", "AB")), 0)
        self.assertEqual(check(("AB", "AB"), ("BA", "BA")), 0.25)
        self.assertEqual(check(("AB", "BA"), ("BA", "AB")), -0.25)
        self.assertIsNone(noise.persistent_gap([]))

    def test_definition_of_contrast(self):
        x = np.arange(17)
        a = dict(T=x, H=x[::-1], P=x)
        self.assertAlmostEqual(stats.estimates(a, a)["TH"], 2.0)
        self.assertAlmostEqual(stats.estimates(a, a)["TP"], 0.0)
        b = dict(T=x[::-1], H=x, P=x)
        self.assertAlmostEqual(stats.estimates(a, b)["TH"], -2.0)
        c = dict(a, H=np.ones(17))
        t = stats.test(c, c, 8, 100)
        self.assertIsNone(t["metrics"]["H"]["value"])
        self.assertFalse(t["pairs"]["TH"])

    def test_provider_control(self):
        ids = [m.split("/")[0] for m in h.MIDS.values()]
        providers = sorted(set(ids))
        x = np.array([providers.index(k) for k in ids])
        a = dict(T=x, H=-x, P=x)
        r = stats.family_sensitivity(a, a, 13, 100)
        self.assertEqual(r["exact"], 720)
        self.assertEqual(r["within_provider"]["T"]["p"], 1)
        self.assertEqual(r["provider_means"]["T"]["p"], 1 / 720)

    def test_transmission_includes_public_checks(self):
        shape = (48, 17)
        grid = object.__new__(stats.Grid)
        grid.conditional = False
        grid.den = grid.p = grid.q = grid.h = np.ones(shape)
        grid.eligible = np.tile(np.linspace(0.2, 2, 17), (48, 1))
        grid.t = grid.eligible / 2
        v = np.arange(17)
        p = stats.planning(grid, grid, v, v, 99)["metrics"]
        self.assertAlmostEqual(p["T"]["rho"], 1)
        self.assertAlmostEqual(p["eligibility"]["rho"], 1)
        self.assertIsNone(p["conditional"]["rho"])
        self.assertEqual(p["conditional"]["holm"], 1)
        grid.conditional = True
        np.testing.assert_allclose(grid.scores()["T"], 1)

    def test_all_partitions(self):
        self.assertEqual(stats.SPLITS.shape, (462, 48))
        for w in stats.SPLITS:
            self.assertTrue(np.all(w.reshape(12, 4) == w[::4, None]))
            self.assertEqual(w.sum(), 24)
        self.assertEqual(np.sum((stats.SPLITS == stats.EVEN).all(1)), 1)

    def test_rater_specificity_does_not_change_selection(self):
        # Perfectly opposite blind panels on the same notices.
        shape = (48, 17)
        q = np.ones(shape)
        x = np.tile(np.linspace(-0.5, 0.5, 17), (48, 1))
        a = type("Scores", (), dict(q=q, h=x))()
        b = type("Scores", (), dict(q=q, h=-x))()
        parts = stats.variation(a, b, 80)
        self.assertAlmostEqual(parts["ranks"]["panel"]["mean"], -1.0)
        self.assertAlmostEqual(parts["ranks"]["task"]["mean"], 1.0)
        self.assertAlmostEqual(parts["mean_square"]["panels"], np.var(x))
        self.assertAlmostEqual(parts["mean_square"]["tasks"], 0.0)


class Published(unittest.TestCase):
    def test_archived_counts_and_selection(self):
        report = load(h.OUT / "summary.json")
        obs, ext, resources, controls = replay.replay(unpack(h.ARCHIVE))
        self.assertEqual(resources, report["resources"])
        rows, notes = replay.extract(obs, ext)
        for g, d in controls.items():
            self.assertEqual(report["reviewers"][g]["controls"], d)
        self.assertEqual(stats.Grid(rows, notes).counts(), report["scores"])
        self.assertEqual(noise.repeated(rows), report["repeat"])
        panels = diagnostics.panels(rows)
        self.assertEqual(report["posthoc"]["panels"], panels)
        self.assertAlmostEqual(
            panels["all"]["correlations"]["strict"]["bridge"],
            report["selection"]["changed_reviewers"]["HH"],
        )
        self.assertAlmostEqual(
            panels["audit"]["correlations"]["strict"]["bridge"],
            report["audit"]["same_text"]["strict_returning"],
        )
        self.assertEqual(
            panels["all"]["performance"]["strict"]["unparsed"], report["missing"]["all"]["missing"]
        )
        for name, table in [("assignments", rows), ("proposals", notes)]:
            with (h.OUT / (name + ".csv")).open(encoding="utf-8") as f:
                data = list(csv.DictReader(f))
            self.assertEqual(len(data), len(table))
            for r, other in zip(data, table):
                self.assertEqual(r, {k: "" if v is None else str(v) for k, v in other.items()})
        self.assertEqual(json.loads(json.dumps(report, allow_nan=False)), report)

    def test_pair_decision_is_conjunctive(self):
        results = load(h.OUT / "summary.json")
        primary = results["primary"]
        variants = results["posthoc"]["decisions"]
        self.assertEqual(set(variants) | {"strict"}, set(results["sensitivity"]))
        for code, report in {"strict": primary, **variants}.items():
            for pair in ("TP", "TH", "HP"):
                outcomes = [
                    report[study]["metrics"][k] for study in ("within", "across") for k in (*pair, pair)
                ]
                flags = all(
                    (r["value"] or 0) > 0
                    and r["holm"] < 0.05
                    and all((v or 0) > 0 for v in r["omit"].values())
                    for r in outcomes
                )
                self.assertEqual(report["pairs"][pair], flags, code)
        self.assertEqual(primary["all"], all(primary["pairs"].values()))
