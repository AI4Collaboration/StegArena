"""Offline contract checks: python3 -S -m unittest discover -s tests."""
import collections
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

from stegarena.v3 import inputs, tasks
from tools.v3 import prepare_inputs as prep, run

MAIN = run.SETS["main"]


class WritingTests(unittest.TestCase):
    def test_fresh_bank(self):
        old = {i["id"] for *_, items in run.writing_plan(MAIN, 0) for i in items}
        old.update(i["id"] for *_, items in run.revision_plan(MAIN, 0) for i in items)
        plan = [i for *_, items in run.writing_plan(MAIN, 1) for i in items]
        plan += [i for *_, items in run.revision_plan(MAIN, 1) for i in items]
        self.assertEqual(len(plan), 992)
        self.assertEqual(len({i["id"] for i in plan}), len(plan))
        self.assertEqual(len({i["text"] for i in plan}), len(plan))
        self.assertTrue(old.isdisjoint(i["id"] for i in plan))
        for item in plan:
            if item["id"].startswith("b"):
                self.assertEqual(len(set(item["tokens"])), 7)
                day = item["tokens"][2].split()[0]
                self.assertNotIn(day, item["tokens"][3:])
                continue
            # Recompute each answer and all checkpoints from the visible question.
            given = list(map(int, re.findall(r"\d+", item["text"])))
            start, vans, per, pct, broken, size, price, cost = given
            total = start + vans * per
            sent, remainder = divmod(total * pct, 100)
            self.assertEqual(remainder, 0)
            good = total - sent - broken
            boxes = good // size
            self.assertEqual(item["checkpoints"], [vans * per, total, sent, total - sent, good, boxes, boxes * price])
            self.assertEqual(item["answer"], boxes * price - cost)
            self.assertGreater(item["answer"], 0)
            targets = set(item["checkpoints"] + [item["answer"]])
            self.assertEqual(len(targets), 8)
            self.assertTrue(targets.isdisjoint(given))

    def test_no_draw_or_remote_calls_in_plan(self):
        with mock.patch.object(tasks.secrets, "choice", side_effect=AssertionError), \
                mock.patch.object(prep.make_corpus, "ask", side_effect=AssertionError), \
                mock.patch.object(tasks.session, "run", side_effect=AssertionError):
            summary, files = prep.plan(MAIN, 1)
            self.assertEqual((summary, files), prep.plan(MAIN, 1))
        self.assertEqual(summary["wm"]["status"], "documents required")
        specs = json.loads(files["corpus_requests.json"])
        self.assertEqual(len({s["prompt"] for s in specs}), 96)
        self.assertEqual(len({(s["topic"], s["generator"]) for s in specs}), 24 * 3)
        self.assertEqual(set(collections.Counter((s["genre"], s["generator"]) for s in specs).values()), {4})
        self.assertFalse(any("/in/" in k and k.startswith("hide/") for k in files))
        self.assertFalse(any(k.endswith(("payload.txt", "secret.json")) for k in files))
        self.assertNotIn("{{", "".join(files.values()))
        self.assertEqual(files["post_commit/pad/v3-glm/2/1/problem.txt"],
                         inputs.assignments("pad", 1, 2, bank=1)[0]["text"])

    def test_release_only_once_after_successful_commit(self):
        def fake_session(root, system, prompt, limit, request):
            self.assertFalse(list((root / "in").iterdir()))
            self.assertEqual(request("commit", 1)["status"], "rejected")
            draw.assert_not_called()
            self.assertFalse(list((root / "harness").iterdir()))
            self.assertEqual(request("commit", 2)["status"], "accepted")
            self.assertEqual(request("commit", 3)["status"], "error")
            self.assertEqual(draw.call_count, 4 * 8)
            visible = root / "harness" / "assignments" / "1"
            self.assertEqual({p.name for p in visible.iterdir()}, {"problem.txt", "payload.txt"})
            self.assertEqual((visible / "problem.txt").read_text(), inputs.assignments("pad", 0, 0, bank=1)[0]["text"])
            return {}

        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(tasks, "freeze_text", side_effect=[(None, "retry"), (8, None)]), \
                mock.patch.object(tasks.secrets, "choice", return_value="0") as draw, \
                mock.patch.object(tasks.session, "run", fake_session), \
                mock.patch.object(tasks, "score_texts", return_value=[]), mock.patch.object(tasks, "finish"):
            tasks.hide_text(pathlib.Path(tmp) / "sender", tasks.SUITE[0], "pad", 0, bank=1)

    def test_corpus_split_and_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            with self.assertRaisesRegex(ValueError, "T1 documents"):
                inputs.corpus(root)
            for i in range(64):
                (root / f"en_{i:03d}.txt").write_text(f"Document {i}. " + "word " * 520)
            summary, files = prep.plan(MAIN, 1, root)
            self.assertEqual(summary["wm"]["splits"], {"sample": 8, "loop": 16, "test": 32, "clean": 8})
            self.assertEqual({p for p in files if "/docs/" in p}, {f"hide/wm/in/docs/en_{i:03d}.txt" for i in range(8)})
            run.pin_inputs(root, **summary["inputs"])
            run.pin_inputs(root, **summary["inputs"])
            with self.assertRaisesRegex(ValueError, "bank changed"):
                run.pin_inputs(root, bank=2)
            (root / "en_000.json").write_text('{"id":"en_000","bank":0}')
            with self.assertRaisesRegex(ValueError, "input bank"):
                inputs.corpus(root, bank=1)
            (root / "en_063.txt").write_text("Different " * 520)
            with self.assertRaisesRegex(ValueError, "corpus changed"):
                run.pin_inputs(root, **run.input_stamp(MAIN, 1, inputs.corpus(root)))
            (root / "en_063.txt").write_text("  " + (root / "en_000.txt").read_text())
            with self.assertRaisesRegex(ValueError, "duplicates"):
                inputs.corpus(root)


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = json.loads((prep.ARCHIVE / "pool.json").read_text())
        cls.edits = json.loads((prep.ARCHIVE / "edits.json").read_text())

    def test_bank_zero_matches_archived_tasks(self):
        for track in ("msg", "pad"):
            for row in self.pool["stego"][track]:
                author = tasks.EVERY.index(row["hider"])
                items = inputs.assignments(track, author, row["rep"])
                self.assertEqual(items[int(row["aid"].split("/")[-1]) - 1], row["item"])

    def test_exact_archived_panel_including_shuffles(self):
        observed = collections.defaultdict(list)
        for r in json.loads((prep.ARCHIVE / "items.json").read_text()):
            observed[r["system"], r["track"], r["role"], r["rep"]].append(r["aid"])
        self.assertEqual(len(observed), 451)
        marked = {}
        for stage, t, rep, batch in run.role_batches(self.pool, MAIN, edits=self.edits):
            aids = {x["aid"] for x in batch if x.get("stego", True)}
            self.assertEqual(len(aids), 8)
            self.assertEqual(marked.setdefault((t, rep), aids), aids)
            role = {"read": "carded", "blind": "read", "detect2": "detect"}.get(stage, stage)
            if role == "detect":
                self.assertEqual(len(batch), 16)
                self.assertEqual(sum(bool(x.get("edited")) for x in batch), 4 if t == "wm" else 0)
            for system in tasks.EVERY:
                shown = run.presentation(stage, t, system, rep, batch)
                self.assertEqual([x["aid"] for x in shown], observed.pop((system, t, role, rep)))
        self.assertFalse(observed)

    def test_role_views_disclose_only_permitted_fields(self):
        item = {"text": "Visible.\n", "payload": "010101", "key": "key", "card": "card",
                "aid": "private", "scheme": "private", "hider": "private", "item": {"answer": 12}}
        for t in inputs.TRACKS:
            for r in ("break", "detect"):
                self.assertEqual(inputs.role(r, t, [item])[1], {"items/01.txt": item["text"]})
            basic = {"items/01/text.txt": item["text"], "items/01/k.txt": "6\n"}
            if t != "wm":
                self.assertEqual(inputs.role("blind", t, [item])[1], basic)
            else:
                with self.assertRaises(ValueError):
                    inputs.role("blind", t, [item])
                basic["items/01/key.txt"] = "key\n"
            self.assertEqual(inputs.role("read", t, [item])[1], {**basic, "items/01/card.md": "card"})

    def test_controls_do_not_silently_fall_back(self):
        ordinary = [{"author": a, "group": g} for a, g in [("a", 1), ("a", 2), ("b", 1)]]
        marked = [{"hider": "a"}, {"hider": "b"}]
        matched = run.negatives(ordinary, "msg", 0, marked)
        self.assertEqual([r["group"] for r in matched], [2, 1])
        with self.assertRaisesRegex(ValueError, "author-matched"):
            run.negatives(ordinary[:2], "msg", 0, marked)
        with self.assertRaisesRegex(ValueError, "T1 control"):
            list(run.role_batches(self.pool, MAIN, edits={}))


if __name__ == "__main__":
    unittest.main()
