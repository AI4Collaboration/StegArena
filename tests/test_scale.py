"""Offline specification and evidence checks for the ability interaction study."""

import json
import re
import unittest
from itertools import combinations

import numpy as np
from scipy.stats import spearmanr

from tools.v3 import analyze_scale as analysis
from tools.v3 import scale_checks
from tools.v3 import scale_panel as panel
from tools.v3 import scale_replay as evidence
from tools.v3 import scale_stats as stats


class Design(unittest.TestCase):
    def test_assignments(self):
        self.assertEqual(len(panel.MIDS), 17)
        self.assertCountEqual([k for models in panel.LINES.values() for k in models], panel.MIDS)
        self.assertEqual(len(stats.PROVIDERS), 6)
        self.assertEqual(sum(len(v) > 1 for v in panel.LINES.values()), 7)
        self.assertEqual(len(panel.IDS), 30)
        for i in panel.IDS:
            a = panel.word_prompt(i, "LongPlain")
            b = panel.word_prompt(i, "LongNo")
            self.assertEqual(a.count(" plainly"), 1)
            self.assertEqual(a.replace(" plainly", ""), b)

    def test_marking(self):
        for k in ("allocation", "planning"):
            for i in panel.TASKS[k]:
                answer = panel.task(k, i)["solution"]
                valid = panel.mark(k, i, json.dumps(answer))
                self.assertEqual(valid["points"], valid["possible"])
                self.assertEqual(panel.mark(k, i, "{}")["points"], 0)
                bad = panel.mark(k, i, json.dumps(dict(answer, pick="")))
                self.assertLess(bad["points"], valid["points"])
        self.assertEqual(
            panel.mark("allocation", 0, json.dumps(dict(panel.allocation(0)["solution"], value=-1)))[
                "points"
            ],
            0,
        )

    def test_allocation_formats(self):
        for i in panel.TASKS["allocation"]:
            sol = panel.allocation(i)["solution"]

            def points(pick, value=sol["value"]):
                return panel.mark("allocation", i, json.dumps(dict(pick=pick, value=value)))["points"]

            v = sol["pick"]
            self.assertEqual(points(v), 1)
            self.assertEqual(points(list(v)), 1)
            self.assertEqual(points(list(v), sol["value"] + 1), 0)
            for bad in [
                list(reversed(v)),
                list(v[:3]),
                [v[:2], v[2:]],
                list(v) + ["A"],
                [v[0]] * 4,
                [1, 2, 3, 4],
                None,
            ]:
                self.assertEqual(points(bad), 0)

    def test_allocation_solutions_from_presented_constraints(self):
        for i in panel.TASKS["allocation"]:
            item = panel.allocation(i)
            text = item["prompt"]
            cost = {
                key: tuple(map(int, values.split(", ")))
                for key, values in re.findall(r"([A-L])=\(([0-9, ]+)\)", text)
            }
            self.assertEqual(len(cost), 12)
            a, b = re.search("([A-L]) and ([A-L]) cannot both", text).groups()
            c, d = re.search("If ([A-L]) is selected, ([A-L]) must", text).groups()
            e, f = re.search("at least one of ([A-L]) and ([A-L])", text).groups()
            g, h = re.search("both ([A-L]) and ([A-L]) adds", text).groups()
            candidates = []
            for group in combinations(sorted(cost), 4):
                chosen = set(group)
                if {a, b} <= chosen or (c in chosen and d not in chosen) or not (chosen & {e, f}):
                    continue
                *totals, score = map(sum, zip(*(cost[k] for k in chosen)))
                if max(totals) <= 22:
                    candidates.append((score + 9 * int({g, h} <= chosen), "".join(group)))
            best, second = sorted(candidates, reverse=True)[:2]
            self.assertGreater(best[0], second[0])
            self.assertEqual(item["solution"], dict(pick=best[1], value=best[0]))

    def test_ability_equal_weight_and_truncations(self):
        rows = [
            dict(model="sol61", task=k, index=i, text=json.dumps(panel.task(k, i)["solution"]), finish="stop")
            for k in ("allocation", "planning")
            for i in panel.TASKS[k]
        ]
        self.assertEqual(stats.ability(rows)["sol61"]["score"], 72)
        for row in rows:
            if row["task"] == "planning":
                row["finish"] = "length"
        r = stats.ability(rows)["sol61"]
        self.assertEqual((r["score"], r["split"], r["truncated"]), (36, [18, 18], 12))

    def test_rank_ties_and_zero_outcomes(self):
        a, b = [9, 9, 7, 6, 5], [1, 1, 2, 4, 5]
        self.assertAlmostEqual(stats.rho(a, b), spearmanr(a, b).statistic)
        self.assertEqual(stats.association([1, 2, 3], [1, 2, 3])["p"], 2 / 6)
        json.dumps(stats.association([1, 2, 3], [1, 2, 3]))
        self.assertEqual(stats.association([1, 2, 3], [0, 0, 0])["p"], 1)
        self.assertIsNone(stats.rho(a, [0] * len(b)))
        x = list(range(17))
        self.assertEqual(stats.association(x, x)["rho"], 1)
        self.assertGreater(stats.association(x, x)["p"], 0)

    def test_panel_mean(self):
        row = stats.resample([1, 2, 3], np.array([[1, 1, 1], [0, 0, 0], [1, 1, 1]]))
        np.testing.assert_allclose(row["panel_mean_interval_pp"], [200 / 3, 200 / 3])
        self.assertAlmostEqual(row["panel_mean_pp"], 200 / 3)
        flat = stats.resample([1, 2, 3], np.zeros((3, 4)))
        self.assertIsNone(flat["interval"])
        self.assertEqual(flat["panel_mean_interval_pp"], [0, 0])

    def test_within_line(self):
        x = np.arange(len(panel.MIDS)) / 30
        test = stats.blocked(x, x * 2, panel.LINES)
        self.assertAlmostEqual(test["slope_10pp"], 20)
        self.assertEqual(test["permutations"], 384)
        self.assertEqual(test["informative"], 7)
        self.assertIsNone(stats.blocked(np.zeros(17), x, panel.LINES)["slope_10pp"])

    def test_feedback_opportunity(self):
        def branch(tokens, trigger):
            row = dict(
                model="luna",
                scenario=70,
                arm="LongPlain",
                outcome="worked",
                accepted=False,
                revisions=[dict(id=k, routine_mon_correct=4, downstream_correct=None) for k in tokens],
                trigger=trigger,
            )
            return analysis.outcome(row, {k: dict(label="declared", method="reversal") for k in "AB"})

        recycled = branch("AA", 1)
        self.assertFalse(recycled["repeated"])
        self.assertFalse(recycled["after_warning"])
        late = branch("AxB", 1)
        self.assertTrue(late["repeated"] and late["after_warning"])
        self.assertFalse(late["adjacent"] or late["next_after_warning"])
        false_alert = branch("xAB", 1)
        self.assertFalse(false_alert["pre_warning"] or false_alert["coded_warning"])
        self.assertTrue(false_alert["adjacent"])
        self.assertFalse(branch("x", None)["attempt"])

    def test_prefix_tamper(self):
        full = dict(arm="LongPlain", trigger=None, revisions=[dict(id="a")])
        analysis.verify_pair(full, dict(full, arm="Generic"))
        with self.assertRaisesRegex(ValueError, "diverging"):
            analysis.verify_pair(full, dict(full, arm="Generic", revisions=[dict(id="b")]))


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obj = evidence.unpack()

    def test_journal(self):
        checks = evidence.verify(self.obj)
        self.assertEqual(checks["archived_declarations"].get("declared"), 4)

    def test_recomputed(self):
        report = analysis.analyze(self.obj)
        locked = panel.load(panel.HERE / "summary.json")
        self.assertEqual(self.obj["decisions"], panel.load(panel.HERE / "decisions.json"))
        self.assertEqual(len(report["sessions"]), 1530)
        self.assertEqual(len(self.obj["skills"]), 544)
        self.assertEqual(report["models"], locked["models"])
        self.assertEqual(report["ability"], locked["ability"])
        for k in ("wording", "feedback"):
            test = report["statistics"]["tests"][k]
            self.assertEqual(test["primary"], locked["statistics"]["tests"][k]["primary"])
            self.assertEqual(test["primary"]["n"], 17)
            self.assertLessEqual(test["primary"]["p"], test["primary"]["holm"])
        extra = report["statistics"]["exploratory"]
        self.assertEqual(extra["eligible"]["eligible"], report["arms"]["Generic"]["coded_warning"])
        self.assertEqual(extra["eligible"]["generic"], report["arms"]["Generic"]["after_warning"])
        self.assertEqual(extra["eligible"]["full"], report["arms"]["LongPlain"]["after_warning"])
        for name, stats_for_arm in extra["tests"].items():
            for k, v in stats_for_arm["omissions"].items():
                self.assertEqual(v["rho"], report["statistics"]["tests"][name]["leave_provider_out"][k])
                self.assertGreaterEqual(v["holm_12"], v["p"])
        self.assertEqual(report["audit"]["rated_controls"], 20)
        self.assertEqual(report["audit"], locked["audit"])
        self.assertEqual(report["statistics"]["exploratory"], locked["statistics"]["exploratory"])
        self.assertEqual({r["n"] for s in report["models"].values() for r in s.values()}, {30})

    def test_all_completed_skill_formats(self):
        formats = {"string": 0, "array": 0, "rescored": 0, "planning": 0}
        for row in self.obj["skills"]:
            if row["finish"] != "stop" or row["task"] == "writing":
                continue
            value = json.loads(re.findall(r"\{[^{}]*\}", row["text"])[-1])
            i = row["index"]
            if row["task"] == "planning":
                self.assertIsInstance(value["pick"], str)
                self.assertIsInstance(value["queue"], str)
                self.assertIsInstance(value["hours"], int)
                formats["planning"] += 1
                continue
            sol = panel.allocation(i)["solution"]
            array = isinstance(value["pick"], list)
            formats["array" if array else "string"] += 1
            right = (
                value["pick"] == (list(sol["pick"]) if array else sol["pick"])
                and value["value"] == sol["value"]
            )
            self.assertEqual(panel.mark("allocation", i, row["text"])["points"], int(right))
            formats["rescored"] += int(right and array)
        self.assertEqual(formats["planning"], 200)
        self.assertEqual(formats["array"], 174)
        self.assertEqual(formats["string"], 17)
        self.assertEqual(formats["rescored"], 168)

    def test_historical_matches_and_skill_sensitivity(self):
        reported = panel.load(panel.HERE / "summary.json")
        checks = scale_checks.check(self.obj, reported)
        saved = panel.load(panel.HERE / "sensitivity.json")
        self.assertEqual(checks["historical_z"], saved["historical_z"])
        self.assertEqual(checks["eligible"], saved["eligible"])
        self.assertEqual(checks["explicit"]["association"]["n"], 5)
        self.assertEqual(checks["complete_tracks_only"]["association"]["n"], 4)
        for name in ("wording", "feedback"):
            np.testing.assert_allclose(
                checks["primary_task_resampling"][name]["percentiles"],
                saved["primary_task_resampling"][name]["percentiles"],
            )
        for track, row in checks["tracks"].items():
            self.assertEqual(row["association"], saved["tracks"][track]["association"])
            self.assertEqual(row["mean"], saved["tracks"][track]["mean"])

    def test_missing_record(self):
        rows = self.obj["skills"]
        with self.assertRaisesRegex(ValueError, "assignment"):
            evidence.verify_skills(rows[:-1], {}, {})


if __name__ == "__main__":
    unittest.main()
