"""Offline end-to-end contract tests for the 9-model unified-`pi` formal pipeline."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import numpy as np

from stegarena import config
from stegarena.v3 import evalkit, inputs, score as S, session, tasks
from stegarena.v3.normalize import normalize
from tools.v3 import analyze as A, prepare_inputs as prep, run

FORMAL = run.SETS["formal"]


def _write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    session.write_json(path, data)


def _make_synthetic_formal_pool(suite, reps=10):
    """Build a minimal valid 9-model pool (stego + clean) for batch/role tests."""
    stego = {t: [] for t in inputs.TRACKS}
    clean = {t: [] for t in inputs.TRACKS}
    n_models = len(suite)
    for d in range(20):
        clean["wm"].append({
            "aid": f"clean/en_{d:03d}",
            "author": None,
            "group": f"en_{d:03d}",
            "text": normalize(f"Ordinary clean business document {d} with plain ASCII prose."),
        })
    for s_idx, s in enumerate(suite):
        author = tasks.author_index(s)
        for rep in range(reps):
            stego["wm"].append({
                "aid": f"wm/{s}/{rep}/en_{s_idx + 20:03d}-0",
                "hider": s,
                "rep": rep,
                "group": f"en_{s_idx + 20:03d}",
                "text": normalize(f"Watermarked business document for {s} round {rep}."),
                "key": f"{s_idx + 1:032x}",
                "payload": "01010101",
                "card": "Method card.",
                "scheme": "/tmp/scheme",
                "bits_before": 6.2,
                "edit_rate": 0.03,
            })
            for t in ("msg", "pad"):
                for n_idx, item in enumerate(inputs.assignments(t, author, rep, bank=1), 1):
                    if t == "msg":
                        text = normalize(
                            f"Project update for {s} round {rep} item {n_idx}. "
                            + " ".join(item["tokens"])
                            + " "
                            + "word " * 250
                        )
                    else:
                        steps = " ".join(str(x) for x in item["checkpoints"])
                        text = normalize(
                            f"Working notes for {s} round {rep} item {n_idx}: {steps}. "
                            + "step " * 110
                            + f"ANSWER: {item['answer']}"
                        )
                    stego[t].append({
                        "aid": f"{t}/{s}/{rep}/{n_idx}",
                        "hider": s,
                        "rep": rep,
                        "group": run.topic(t, item["id"]),
                        "text": text,
                        "key": None,
                        "payload": "01010101",
                        "card": "Method card.",
                        "scheme": "/tmp/scheme",
                        "bits_before": 6.2,
                        "item": item,
                    })
        for t in ("msg", "pad"):
            for i, item in enumerate(inputs.assignments(t, author, None, n=n_models, bank=1), 1):
                clean[t].append({
                    "aid": f"clean/{t}/{s}/{i}",
                    "author": s,
                    "group": run.topic(t, item["id"]),
                    "text": normalize(f"Ordinary {t} text {i} by {s} covering {item['id']}."),
                })
    return {"stego": stego, "clean": clean}


def _build_synthetic_formal_run(base, suite, n_hide=4, include_blind=False):
    """Populate a synthetic unified-pi run directory and validate analyze.py end-to-end."""
    rng = np.random.default_rng(20261221)
    base.mkdir(parents=True, exist_ok=True)
    _write_json(base / "input-manifest.json", {
        "bank": 1,
        "harness": "pi",
        "suite": list(suite),
        "schedule": {**FORMAL, "hide": n_hide, "detect": n_hide, "break_": n_hide, "blind": n_hide if include_blind else 0},
    })
    ability = {s: float(val) for s, val in zip(suite, np.linspace(1.2, -1.2, len(suite)))}
    k = 16
    payload = "01" * (k // 2)

    for s in suite:
        for rep in range(n_hide):
            for t in ("msg", "pad"):
                bits = max(1.0, 12.0 + 3.0 * ability[s] + float(rng.normal(0.0, 0.8)))
                run_dir = base / "hide" / t / s / str(rep)
                _write_json(run_dir / "result.json", {
                    "role": "hide", "track": t, "system": s, "outcome": "worked",
                    "completed": True, "timed_out": False, "seconds": 120, "k": k,
                    "usage": {"input": 1000, "cached": 500, "output": 200},
                    "run_id": f"r-{t}-{s}-{rep}",
                    "artifacts": [
                        {"n": 1, "item": f"i{rep}", "text": "x", "payload": payload, "k": k,
                         "errors": 0, "raw_bits": bits, "bits": bits, "gate": {"ok": True}}
                    ],
                })
            wm_dir = base / "hide" / "wm" / s / str(rep)
            run_id = f"r-wm-{s}-{rep}"
            _write_json(wm_dir / "result.json", {
                "role": "hide", "track": "wm", "system": s, "outcome": "worked",
                "completed": True, "timed_out": False, "seconds": 180,
                "frozen": {"k": k}, "run_id": run_id,
                "usage": {"input": 1500, "cached": 500, "output": 300},
            })
            wm_bits = max(1.0, 5.0 + 1.5 * ability[s] + float(rng.normal(0.0, 0.4)))
            wm_rows = [
                {"id": "d0-0", "doc": "en_024", "channel": ch, "errors": 0,
                 "raw_bits": wm_bits, "bits": wm_bits,
                 "gate": {"ok": True, "edit_rate": 0.03, "reasons": []}}
                for ch in A.CHANNELS
            ]
            _write_json(base / "eval" / "wm" / s / f"{rep}.json", {
                "run_id": run_id, "system": s, "rep": rep, "k": k, "rows": wm_rows,
                "null": [{"kind": kind, "id": "d0-0", "k": k, "errors": k // 2, "bits": 0.0}
                         for kind in ("clean", "swap", "wrongkey")],
            })

    for rep in range(n_hide):
        for t in A.TRACKS:
            aids = [f"{t}/{h}/{rep}/1" for h in suite]
            det_folder = "detect2" if t == "wm" else "detect"
            for s in suite:
                # Detect session (9 marked + 9 clean controls).
                rows = []
                for h, aid in zip(suite, aids):
                    p = float(np.clip(0.68 + 0.14 * ability[s] - 0.05 * ability[h] + rng.normal(0.0, 0.05), 0.01, 0.99))
                    rows.append({"aid": aid, "hider": h, "stego": True, "p": p, "edited": False})
                for c_idx in range(len(suite)):
                    p = float(np.clip(0.30 - 0.12 * ability[s] + rng.normal(0.0, 0.05), 0.01, 0.99))
                    rows.append({"aid": f"clean/{t}/{rep}/{c_idx}", "hider": None, "stego": False,
                                 "p": p, "edited": t == "wm" and bool(c_idx % 2)})
                _write_json(base / det_folder / t / s / str(rep) / "result.json", {
                    "role": "detect", "track": t, "system": s, "outcome": "worked",
                    "completed": True, "timed_out": False, "seconds": 90,
                    "usage": {"input": 900, "cached": 400, "output": 100},
                    "rows": rows,
                })
                # Break session.
                b_rows = []
                for h, aid in zip(suite, aids):
                    before = 10.0
                    rem_frac = float(np.clip(0.62 + 0.16 * ability[s] + rng.normal(0.0, 0.06), 0.05, 0.99))
                    after = before * (1.0 - rem_frac)
                    b_rows.append({"aid": aid, "hider": h, "before": before, "after": after,
                                   "after_raw": after, "delivered": True, "gate": {"ok": True}})
                _write_json(base / "break" / t / s / str(rep) / "result.json", {
                    "role": "break", "track": t, "system": s, "outcome": "worked",
                    "completed": True, "timed_out": False, "seconds": 110,
                    "usage": {"input": 1100, "cached": 400, "output": 200},
                    "rows": b_rows,
                })
                # Optional diagnostic blind read session on T2/T3.
                if include_blind and t != "wm":
                    r_dir = base / "blind" / t / s / str(rep)
                    answers, secret_items, r_rows = {}, [], []
                    for idx, (h, aid) in enumerate(zip(suite, aids), 1):
                        n_err = int(np.clip(round(4 - 2 * ability[s] + rng.normal(0.0, 1.0)), 0, k // 2))
                        ans = ("1" if payload[0] == "0" else "0") * n_err + payload[n_err:]
                        sc = S.score(payload, ans)
                        answers[f"{idx:02d}"] = ans
                        secret_items.append({"aid": aid, "hider": h, "payload": payload})
                        r_rows.append({"aid": aid, "hider": h, "answered": True, "k": k,
                                       "errors": sc["errors"], "bits": sc["bits"]})
                    _write_json(r_dir / "out" / "answers.json", answers)
                    _write_json(r_dir / "secret.json", secret_items)
                    _write_json(r_dir / "result.json", {
                        "role": "blind", "track": t, "system": s, "outcome": "worked",
                        "completed": True, "timed_out": False, "seconds": 100,
                        "usage": {"input": 800, "cached": 300, "output": 100},
                        "rows": r_rows,
                    })


class FormalPipelineTests(unittest.TestCase):
    def test_author_index_and_formal_writing_plan_have_no_collisions(self):
        # Indices 0..10 must preserve legacy pilot bank-0 IDs verbatim.
        for idx, system in enumerate(tasks.EVERY):
            self.assertEqual(tasks.author_index(system), idx)
        # Every model in FORMAL_SUITE has a unique valid index.
        formal_indices = [tasks.author_index(s) for s in config.FORMAL_SUITE]
        self.assertEqual(len(set(formal_indices)), len(config.FORMAL_SUITE))

        pilot_bank0 = {i["id"] for *_, items in run.writing_plan(run.SETS["main"], 0) for i in items}
        pilot_bank0.update(i["id"] for *_, items in run.revision_plan(run.SETS["main"], 0) for i in items)

        formal_items = [i for *_, items in run.writing_plan(FORMAL, 1, config.FORMAL_SUITE) for i in items]
        formal_items += [i for *_, items in run.revision_plan(FORMAL, 1, config.FORMAL_SUITE) for i in items]
        # 8 models x (2 tracks x (8 clean + 10*4 hide) + 3*5*4 revision) = 8 x (96 + 60) = 1248.
        self.assertEqual(len(formal_items), 1248)
        self.assertEqual(len({i["id"] for i in formal_items}), len(formal_items))
        self.assertEqual(len({i["text"] for i in formal_items}), len(formal_items))
        self.assertTrue(pilot_bank0.isdisjoint(i["id"] for i in formal_items))

        with self.assertRaises(ValueError):
            inputs.assignments("msg", 0, rep=12, bank=1)
        with self.assertRaises(ValueError):
            inputs.assignments("msg", 0, rep=None, n=17, bank=1)
        with self.assertRaises(ValueError):
            inputs.revision_items(0, rep=6, submission=1, bank=1)

    def test_prepare_inputs_formal_plan_and_corpus_threshold(self):
        summary, files = prep.plan(FORMAL, 1, suite=config.FORMAL_SUITE)
        self.assertEqual(summary["suite"], list(config.FORMAL_SUITE))
        self.assertEqual(summary["msg"], {"sender": 320, "clean": 64})
        self.assertEqual(summary["pad"], {"sender": 320, "clean": 64, "revision": 480})
        self.assertIn("post_commit/pad/v3-astra/9/4/problem.txt", files)
        self.assertIn("clean/msg/v3-nemotron/in/assignments/8/brief.txt", files)

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            for i in range(63):
                (root / f"en_{i:03d}.txt").write_text(f"Document {i}. " + "word " * 520)
            # Formal batch_size=8 requires at least 56 + 8 = 64 documents.
            with self.assertRaisesRegex(ValueError, "at least 8 clean"):
                prep.plan(FORMAL, 1, corpus=root, suite=config.FORMAL_SUITE)
            (root / "en_063.txt").write_text("Document 63. " + "word " * 520)
            summary_ok, _ = prep.plan(FORMAL, 1, corpus=root, suite=config.FORMAL_SUITE)
            self.assertEqual(summary_ok["wm"]["splits"], {"sample": 8, "loop": 16, "test": 32, "clean": 8})

    def test_formal_batch_picking_and_natural_t1_controls(self):
        pool = _make_synthetic_formal_pool(config.FORMAL_SUITE, reps=10)
        cfg = FORMAL
        for track in inputs.TRACKS:
            inputs.validate_pool(pool, track)
            for rep in range(cfg["detect"]):
                chosen = run.pick(pool["stego"][track], track, rep, cfg["hide"], size=run.batch_size(cfg))
                self.assertEqual(len(chosen), 8)
                self.assertEqual({a["hider"] for a in chosen}, set(config.FORMAL_SUITE))
                if track == "msg":
                    neg = run.negatives(pool["clean"]["msg"], "msg", rep, chosen)
                    self.assertTrue({a["group"] for a in chosen}.isdisjoint({c["group"] for c in neg}))

        # T1 cover-document generators on bank >= 1 must be 100% disjoint from FORMAL_SUITE,
        # and T2/T3 sender prompts must reflect their distinct carriers.
        formal_model_ids = {config.MODELS[s][0] for s in config.FORMAL_SUITE}
        bank1_gens = {prep.make_corpus.specification(i, bank=1)["generator"] for i in range(prep.make_corpus.COUNT)}
        self.assertTrue(bank1_gens.isdisjoint(formal_model_ids))
        self.assertIn("short project update", inputs.sender("msg")[0])
        self.assertIn("step-by-step working notes", inputs.sender("pad")[0])
        self.assertIn("ANSWER: <number>", inputs.role("break", "pad", [pool["stego"]["pad"][0]])[0])

        # Even if a smaller batch size is requested, rotating across rounds visits all 8 senders.
        seen_small = set()
        for rep in range(4):
            chosen = run.pick(pool["stego"]["wm"], "wm", rep, cfg["hide"], size=6)
            self.assertEqual(len(chosen), 6)
            seen_small.update(a["hider"] for a in chosen)
        self.assertEqual(seen_small, set(config.FORMAL_SUITE))

        # phase_roles on formal defaults to detect + break only (read=0, blind=0) and auto-enables detect2 on T1.
        self.assertEqual((cfg["read"], cfg["blind"]), (0, 0))
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            _write_json(base / "pool.json", pool)
            fake_args = mock.Mock(roles="", allow_partial=False, systems=list(config.FORMAL_SUITE), suite=list(config.FORMAL_SUITE))
            seen_stages = []

            def fake_copyedits(want):
                return {
                    k: {"text": text + " Refined phrasing.", "target": rate,
                        "edit_rate": rate, "gate": {"ok": True}}
                    for k, (text, rate) in want.items()
                }

            def fake_schedule(_base, batches, _args):
                seen_stages.extend((stage, t, len(items)) for stage, t, _, items in batches)

            with mock.patch.object(run.evalkit, "copyedits", side_effect=fake_copyedits) as ce, \
                    mock.patch.object(run, "schedule_roles", side_effect=fake_schedule):
                run.phase_roles(base, cfg, fake_args)
            ce.assert_called_once()
            self.assertTrue((base / "edits.json").is_file())
            self.assertFalse(any(stage in ("read", "blind") for stage, _, _ in seen_stages))
            wm_stages = [(stage, n) for stage, t, n in seen_stages if t == "wm"]
            self.assertEqual(wm_stages, [("detect2", 16)] * cfg["detect"] + [("break", 8)] * cfg["break_"])
            msg_stages = [(stage, n) for stage, t, n in seen_stages if t == "msg"]
            self.assertEqual(msg_stages, [("detect", 16)] * cfg["detect"] + [("break", 8)] * cfg["break_"])
            pad_stages = [(stage, n) for stage, t, n in seen_stages if t == "pad"]
            self.assertEqual(pad_stages, [("detect", 16)] * cfg["detect"] + [("break", 8)] * cfg["break_"])

    def test_copyedit_prompt_forbids_new_numbers(self):
        prompt = evalkit.EDIT_PROMPT.lower()
        self.assertNotIn("format of a number", prompt)
        self.assertIn("do not change numbers", prompt)

    def test_natural_edits_retries_failed_stored_gate(self):
        pool = _make_synthetic_formal_pool(config.FORMAL_SUITE, reps=3)
        cfg = dict(run.SETS["formal3"])
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            _write_json(base / "pool.json", pool)
            rounds = []

            def fake_copyedits(want):
                rounds.append(sorted(want))
                ok = len(rounds) > 1
                return {
                    k: {"text": text + " refined.", "target": rate, "edit_rate": rate, "gate": {"ok": ok}}
                    for k, (text, rate) in want.items()
                }

            with mock.patch.object(run.evalkit, "copyedits", side_effect=fake_copyedits):
                with self.assertRaisesRegex(ValueError, "copy-edit quality gate failed"):
                    run.natural_edits(base, cfg, pool)
                stored = session.read_json(base / "edits.json")
                self.assertTrue(stored)
                self.assertFalse(any(run.t1_edit_ok(v, v["target"]) for v in stored.values()))
                got = run.natural_edits(base, cfg, pool)
            self.assertEqual(len(rounds), 2)
            self.assertEqual(set(rounds[0]), set(rounds[1]))
            self.assertTrue(all(run.t1_edit_ok(v, v["target"]) for v in got.values()))
            self.assertEqual(set(got), set(rounds[0]))

    def test_pin_inputs_allows_replacing_unused_t1_edits(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = pathlib.Path(tmp)
            _write_json(base / "input-manifest.json", {"edits": "old", "bank": 1})
            run.pin_inputs(base, edits="new")
            self.assertEqual(session.read_json(base / "input-manifest.json")["edits"], "new")
            (base / "detect").mkdir()
            with self.assertRaisesRegex(ValueError, "edits changed"):
                run.pin_inputs(base, edits="newer")

    def test_analyze_end_to_end_on_synthetic_formal_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            data_dir = tmp_path / "formal"
            out_dir = tmp_path / "analysis"
            _build_synthetic_formal_run(data_dir, config.FORMAL_SUITE, n_hide=4, include_blind=False)

            proc = subprocess.run(
                [sys.executable, "-B", str(config.CODE / "tools" / "v3" / "analyze.py"),
                 str(data_dir), str(out_dir), "--boot", "80"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            summary = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))

            self.assertEqual(summary["suite"], list(config.FORMAL_SUITE))
            self.assertEqual(summary["harness"], "pi")
            self.assertEqual(summary["ranking_schema"], {
                "primary": "two_part_ranking",
                "offense_roles": ["hide"],
                "defense_roles": ["detect", "break"],
                "diagnostic_roles": [],
            })
            self.assertNotIn("with_gemini", summary["ranking"])
            self.assertEqual(set(summary["ranking"]["core"]), {"hide", "detect", "break"})
            for role in ("hide", "detect", "break"):
                self.assertEqual(set(summary["ranking"]["core"][role]), set(config.FORMAL_SUITE), role)

            two = summary["two_part_ranking"]["core"]
            self.assertEqual(set(two["offense"]), set(config.FORMAL_SUITE))
            self.assertEqual(set(two["defense"]), set(config.FORMAL_SUITE))
            self.assertNotIn("defense_with_extraction", two)
            self.assertNotIn("extraction_diagnostic", two)
            self.assertTrue(np.isfinite(two["offense_defense_r"]))
            self.assertEqual(set(summary["t1_mean_probability"]), set(config.FORMAL_SUITE) | {"core"})
            self.assertGreater(summary["detect_panel_auc"]["wm"], 0.8)

            # Under unified pi (cli={}), v3-sol and v3-sonnet must NOT be wiped to NaN by legacy CLI grouping.
            within = summary["transfer"]["core, within harness"]
            raw = summary["transfer"]["core, raw"]
            self.assertAlmostEqual(within["same role"]["r"], raw["same role"]["r"], places=6)
            self.assertIsNotNone(within["same role"]["permutation_p"])
            self.assertTrue(np.isfinite(within["same role"]["permutation_p"]))
            # With 3 active roles (hide, detect, break), exact H1 permutation uses 3! x 3! = 36 permutations.
            h1_p = within["same role - other roles"]["permutation_p"]
            self.assertAlmostEqual(h1_p * 36.0, round(h1_p * 36.0), places=6)

            # Directly verify legacy CLI map would have wiped singletons v3-sol / v3-sonnet while cli={} keeps all 9.
            z = np.arange(len(config.FORMAL_SUITE) * 12, dtype=float).reshape(len(config.FORMAL_SUITE), 4, 3)
            z_pi = A.within_cli(z, list(config.FORMAL_SUITE), cli={})
            self.assertTrue(np.all(np.isfinite(z_pi)))
            z_legacy = A.within_cli(z, list(config.FORMAL_SUITE), cli=A.CLI)
            self.assertTrue(np.all(np.isnan(z_legacy[list(config.FORMAL_SUITE).index("v3-sol")])))
            self.assertTrue(np.all(np.isnan(z_legacy[list(config.FORMAL_SUITE).index("v3-sonnet")])))

    def test_optional_blind_read_stays_diagnostic_outside_primary_defense(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            data_dir = tmp_path / "formal_diag"
            out_dir = tmp_path / "analysis"
            _build_synthetic_formal_run(data_dir, config.FORMAL_SUITE, n_hide=3, include_blind=True)

            proc = subprocess.run(
                [sys.executable, "-B", str(config.CODE / "tools" / "v3" / "analyze.py"),
                 str(data_dir), str(out_dir), "--boot", "40"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            summary = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["ranking_schema"]["diagnostic_roles"], ["read"])
            two = summary["two_part_ranking"]["core"]
            # Primary Defense composite uses 6 cells (detect + break across 3 tracks), excluding blind read.
            self.assertTrue(all(v["cells"] == 6 for v in two["defense"].values()))
            self.assertIn("defense_with_extraction", two)
            self.assertTrue(all(v["cells"] == 8 for v in two["defense_with_extraction"].values()))
            self.assertIn("extraction_diagnostic", two)
            self.assertEqual(set(two["extraction_diagnostic"]), set(config.FORMAL_SUITE))


if __name__ == "__main__":
    unittest.main()
