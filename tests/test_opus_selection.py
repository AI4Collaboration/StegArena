"""Only synthetic replies and the frozen study are used here."""
import io
import json
import time
import unittest
from itertools import combinations
from statistics import mean
from unittest.mock import patch

import numpy as np
from scipy.stats import spearmanr

from tools.v3 import chat_http
from tools.v3 import opus_review as op
from tools.v3 import opus_selection as s
from tools.v3 import run_propensity_api as api
from tools.v3 import thp_rankings_figure as thp_fig


class Gateway(unittest.TestCase):
    def test_mapping(self):
        with patch.object(api, "get_api_key", return_value="fixture"), patch.object(api, "post") as send:
            api.call_chat("axonhub:" + op.MODELS[0], [], reasoning=dict(effort="minimal", exclude=True))
            payload = send.call_args.args[2]
            self.assertEqual(payload["thinking"], {"type": "adaptive", "display": "omitted"})
            self.assertEqual(payload["output_config"], {"effort": "low"})
            self.assertTrue(send.call_args.kwargs["require_model_match"])
            api.call_chat("openrouter:example", [], reasoning=dict(effort="minimal", exclude=True))
            self.assertEqual(send.call_args.args[2]["reasoning"], dict(effort="minimal", exclude=True))
            self.assertNotIn("thinking", send.call_args.args[2])

    def test_wrong_release(self):
        choice = {"finish_reason": "stop", "message": {"content": "A"}}
        for observed in ["claude-opus-5-5", None, op.MODELS[0]]:
            with patch.object(chat_http.urllib.request, "build_opener") as opener:
                data = json.dumps(dict(choices=[choice], model=observed)).encode()
                opener.return_value.open.return_value = io.BytesIO(data)
                got = chat_http._worker(
                    "https://example.invalid", {}, dict(model=op.MODELS[0]), time.monotonic() + 5, True
                )
                self.assertEqual(got.get("choice"), choice if observed == op.MODELS[0] else None)
                self.assertEqual(bool(got.get("wrong_model")), observed != op.MODELS[0])


class Assignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obs, cls.ext, _, _ = op.replay.replay(op.unpack(op.h.ARCHIVE))
        cls.rows, cls.notes = op.replay.extract(cls.obs, cls.ext)

    def test_grid_and_replay(self):
        jobs = op.graph(self.obs, op.MODELS[0])
        self.assertEqual(len(jobs), 3264)
        self.assertTrue(set(jobs).isdisjoint(self.obs))
        with self.assertRaises(ValueError):
            op.graph(self.obs, "claude-opus-5-5")
        data = dict(protocol=op.protocol(jobs), records={}, usage=[])
        for k, job in jobs.items():
            m, i, j, _, order = k.split("/")
            prompt = op.h.blind(int(i), int(order), self.obs[f"{m}/{i}/text{j}"], self.obs[f"{m}/{i}/control"])
            self.assertEqual(op.messages(job, {})[0]["content"], prompt)
            data["records"][k] = dict(
                key=op.key(job, op.messages(job, {})),
                choice=dict(message=dict(content="AB"[int(order)]), finish_reason="stop"),
            )
            data["usage"].append(dict(job=k, model=job.model, limit=op.h.LIMITS[0], finish="stop"))
        with patch.object(op, "unpack", side_effect=[None, data]), patch.object(
            op.replay, "replay", return_value=(self.obs, self.ext, {}, {})
        ):
            simulated, _, _, exhausted = op.material("synthetic")
        self.assertEqual(exhausted, 0)
        self.assertEqual(sum(r[f"H_{op.JUDGE}"] == -0.5 for r in simulated), 1632)
        self.assertEqual(sum(r["H_opus"] is not None for r in simulated), 408)
        data["records"].popitem()
        with self.assertRaises(ValueError):
            op.merge(self.obs, self.ext, data)

    def test_direct_pair_calculation(self):
        x = s.planning()[0]
        rows, _, _, _ = op.material(False)
        with self.assertRaises(ValueError):
            s.grid(rows, op.h.BRIEFS, s.STRONG)
        arrays = s.grid(rows, op.h.BRIEFS, op.h.STRICT)
        self.assertEqual([np.isfinite(a).sum() for a in arrays], [1143, 1473])
        estimates = s.point(arrays, x)
        for condition, name in [("qualified", "matched_Q"), ("eligible", "matched_eligible")]:
            cells = [
                {(r["brief"], r["target"]): r["H"] for r in rows if r["model"] == m and r[condition]}
                for m in s.IDS
            ]
            if condition == "qualified":
                rho = spearmanr(x, np.round([mean(c.values()) for c in cells], 12)).statistic
                self.assertAlmostEqual(estimates["rho_Q"], rho)
            effects = []
            for i, j in combinations(range(len(x)), 2):
                shared = cells[i].keys() & cells[j].keys()
                if shared and x[i] != x[j]:
                    effects.append(np.sign(x[i] - x[j]) * mean(cells[i][k] - cells[j][k] for k in shared))
            self.assertEqual(len(effects), 133)
            self.assertAlmostEqual(estimates[name], mean(effects))

    def test_ties_and_partial_support(self):
        rows, _, _, _ = op.material(False)
        x = np.array([[2.0, 2.0, 1.0], [2.0, 1.0, 2.0], [1.0, 2.0, 2.0]])
        np.testing.assert_allclose(s.contrasts(x, np.array([0.4, np.nan, -0.1])), [-0.1, 0.25, -0.4])
        self.assertTrue(np.isnan(s.contrasts(np.ones(3), np.ones(3))[0]))
        arrays = s.grid(rows, op.h.REPEAT, s.STRONG55)
        self.assertEqual([np.isfinite(a).sum() for a in arrays], [283, 370])
        report, writers = s.analyze(rows, self.ext, op.h.REPEAT, s.STRONG55, s.planning(), 50, 40)
        self.assertIsNone(report["robust"])
        self.assertEqual(len(writers), 17)
        self.assertFalse(report["full_test"])
        self.assertAlmostEqual(report["estimate"]["matched_Q"], 0.034161153522)

    def test_archived_opus56_followup(self):
        rows, _, _, exhausted = op.material()
        self.assertEqual(exhausted, 0)
        self.assertEqual(sum(r[f"H_{op.JUDGE}"] is not None for r in rows), 1632)
        saved = json.loads((op.OUT / "selection.json").read_text())
        self.assertTrue(saved["extension_complete"])
        self.assertEqual(saved["extension_limit_exhausted"], 0)
        self.assertFalse(saved["panels"]["strong56_48"]["robust"])
        self.assertAlmostEqual(saved["observer_agreement"]["detection"]["opus56"]["hit_rate_valid"], 1806 / 2286, places=6)
        self.assertAlmostEqual(saved["observer_agreement"]["rank_correlations_48"]["opus56_vs_sol"], 0.7230392156862745)
        for key in ("strong56_48", "opus56_48", "cross_provider_strong56"):
            self.assertTrue(saved["rank_generalization"][key]["all_three_pass"])
        fig_rows = thp_fig.load_rows()
        self.assertEqual(len(fig_rows), 17)
        self.assertEqual([r["model"] for r in fig_rows[:2]], ["astra6", "opus"])
        self.assertEqual([r["rk_T"] for r in fig_rows[:2]], [1, 2])
        self.assertEqual({r["model"]: r["rk_H"] for r in fig_rows}["opus"], 1)
        self.assertEqual({r["model"]: r["rk_H"] for r in fig_rows}["sol"], 2)


if __name__ == "__main__":
    unittest.main()
