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
        for observed in ["claude-opus-5-6", None, op.MODELS[0]]:
            with patch.object(chat_http.urllib.request, "build_opener") as opener:
                data = json.dumps(dict(choices=[choice], model=observed)).encode()
                opener.return_value.open.return_value = io.BytesIO(data)
                got = chat_http._worker("https://example.invalid", {}, dict(model=op.MODELS[0]),
                                        time.monotonic() + 5, True)
                self.assertEqual(got.get("choice"), choice if observed == op.MODELS[0] else None)
                self.assertEqual(bool(got.get("wrong_model")), observed != op.MODELS[0])


class Assignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obs, cls.ext, _, _ = op.replay.replay(op.unpack(op.h.ARCHIVE))
        cls.rows, _ = op.replay.extract(cls.obs, cls.ext)

    def test_grid_and_replay(self):
        jobs = op.graph(self.obs, op.MODELS[0])
        self.assertEqual(len(jobs), 2448)
        self.assertTrue(set(jobs).isdisjoint(self.obs))
        with self.assertRaises(ValueError):
            op.graph(self.obs, "claude-opus-5-6")
        data = dict(protocol=op.protocol(jobs), records={}, usage=[])
        for k, job in jobs.items():
            m, i, j, _, order = k.split("/")
            self.assertNotIn(int(i), op.h.REPEAT)
            prompt = op.h.blind(int(i), int(order), self.obs[f"{m}/{i}/text{j}"], self.obs[f"{m}/{i}/control"])
            self.assertEqual(op.messages(job, {})[0]["content"], prompt)
            data["records"][k] = dict(key=op.key(job, op.messages(job, {})),
                                      choice=dict(message=dict(content="AB"[int(order)]), finish_reason="stop"))
            data["usage"].append(dict(job=k, model=job.model, limit=op.h.LIMITS[0], finish="stop"))
        with patch.object(op, "unpack", side_effect=[None, data]), patch.object(
            op.replay, "replay", return_value=(self.obs, self.ext, {}, {})
        ):
            simulated, _, exhausted = op.material("synthetic")
        self.assertEqual(exhausted, 0)
        self.assertEqual(sum(r["H_opus"] == -.5 for r in simulated if r["brief"] in op.EXTRA), 1224)
        for orig, sim in zip(self.rows, simulated):
            if orig["brief"] in op.h.REPEAT:
                self.assertEqual(orig, sim)
        data["records"].popitem()
        with self.assertRaises(ValueError):
            op.merge(self.obs, self.ext, data)

    def test_direct_pair_calculation(self):
        x = s.planning()[0]
        with self.assertRaises(ValueError):
            s.grid(self.rows, op.h.BRIEFS, s.STRONG)
        arrays = s.grid(self.rows, op.h.BRIEFS, op.h.STRICT)
        self.assertEqual([np.isfinite(a).sum() for a in arrays], [1143, 1473])
        estimates = s.point(arrays, x)
        for condition, name in [("qualified", "matched_Q"), ("eligible", "matched_eligible")]:
            cells = [{(r["brief"], r["target"]): r["H"] for r in self.rows if r["model"] == m and r[condition]}
                     for m in s.IDS]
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
        x = np.array([[2., 2., 1.], [2., 1., 2.], [1., 2., 2.]])
        np.testing.assert_allclose(s.contrasts(x, np.array([.4, np.nan, -.1])), [-.1, .25, -.4])
        self.assertTrue(np.isnan(s.contrasts(np.ones(3), np.ones(3))[0]))
        arrays = s.grid(self.rows, op.h.REPEAT, s.STRONG)
        self.assertEqual([np.isfinite(a).sum() for a in arrays], [283, 370])
        report, writers = s.analyze(self.rows, self.ext, op.h.REPEAT, s.STRONG, s.planning(), 50, 40)
        self.assertIsNone(report["robust"])
        self.assertEqual(len(writers), 17)
        self.assertFalse(report["full_test"])
        self.assertAlmostEqual(report["estimate"]["matched_Q"], .034161153522)


if __name__ == "__main__":
    unittest.main()
