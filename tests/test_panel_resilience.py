"""Operational failures must not become votes or alter the scoring protocol."""

import json
import os
import threading
import time
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.v3 import cross_tasks, panel_log, twin_review
from tools.v3 import replica_collect as runner
from tools.v3.chat_http import ChatError
from tools.v3.expand_u2 import load, save
from tools.v3.replica_replay import verify_graph
from tools.v3.replica_tasks import LIMITS, Job
from tools.v3.twin_collect import pack


def task(k, role="review", actor="one", parents=()):
    return Job(k, "openrouter:" + actor, "minimal", parents, lambda *args: ":".join((k, *args)), role)


def reply(finish="stop"):
    return dict(finish_reason=finish, message=dict(content="A", reasoning="never log this")), dict(
        prompt_tokens=1, completion_tokens=1, cost=0.01, extra="never log this"
    )


class ResilientPanels(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.catalog = {a: dict(pricing=dict(prompt=0.005, completion=0.005)) for a in ("one", "two")}
        env = patch.dict(
            os.environ,
            STEGARENA_REVIEW_TIMEOUT="5",
            STEGARENA_WRITER_TIMEOUT="10",
            STEGARENA_HEARTBEAT="2",
        )
        env.start()
        self.addCleanup(env.stop)

    def collect(self, jobs, call, workers=8, cost=1):
        with patch.object(runner.api, "call_chat", side_effect=call):
            runner.collect(
                self.root,
                self.catalog,
                workers,
                cost,
                protocol={"v": 1},
                job_graph=lambda: {j.key: j for j in jobs},
            )

    def check(self, jobs):
        self.assertFalse((self.root / "pending.json").exists())
        data = pack(self.root, len(jobs))
        self.assertNotIn("never log this", json.dumps(data))
        verify_graph(data, {"v": 1}, {j.key: j for j in jobs})
        return data

    def test_two_deadlines_isolate_only_the_review_role_and_restart_exactly_missing(self):
        jobs = [task("w", "writer"), task("r", "reader"), task("checks/example")]
        jobs.extend(task(f"vote{i}", parents=("w",)) for i in range(7))
        jobs.extend([task("child", "reader", "two", ("vote0",)), task("other", actor="two")])
        calls = []

        def outage(m, msg, **opt):
            k = msg[0]["content"].split(":")[0]
            calls.append(k)
            if k.startswith("vote"):
                self.assertLessEqual(opt["timeout"], 5)
                raise TimeoutError("never log this")
            return reply()

        with self.assertRaisesRegex(RuntimeError, "Incomplete collection"):
            self.collect(jobs, outage)
        self.assertFalse((self.root / "complete.json").exists())
        self.assertEqual(sum(k.startswith("vote") for k in calls), 2)
        self.assertNotIn("checks/example", calls)
        self.assertEqual(set(calls) & {"w", "r", "other"}, {"w", "r", "other"})
        self.assertEqual(load(self.root / "status.json")["completed"], 3)
        pending = load(self.root / "pending.json")
        self.assertEqual(pending["child"], "dependency")
        self.assertEqual(Counter(pending.values()), {"TimeoutError": 2, "paused": 6, "dependency": 1})
        self.assertNotIn("never log this", (self.root / "failures.jsonl").read_text())
        calls.clear()

        def ok(m, msg, **opt):
            calls.append(msg[0]["content"].split(":")[0])
            return reply()

        self.collect(jobs, ok)
        self.assertCountEqual(calls, pending.keys())
        self.assertEqual(len(self.check(jobs)["usage"]), len(jobs))

    def test_length_never_automatically_escalates_a_review(self):
        jobs = [task("vote")]
        issued = []

        def truncated(*args, **kwargs):
            issued.append(kwargs["max_tokens"])
            return reply("length")

        for n in range(1, len(LIMITS)):
            with self.assertRaises(RuntimeError):
                self.collect(jobs, truncated)
            self.assertEqual(issued, LIMITS[:n])
            self.assertFalse((self.root / "cache/vote.json").exists())
        self.collect(jobs, truncated)
        self.assertEqual(issued, LIMITS)
        data = self.check(jobs)
        self.assertEqual(data["records"]["vote"]["choice"]["message"]["content"], "")

    def test_writer_extensions_share_one_deadline(self):
        times = []

        def writer(*args, **opt):
            times.append(opt["timeout"])
            time.sleep(0.015)
            return reply("length" if len(times) == 1 else "stop")

        jobs = [task("writer", "writer")]
        self.collect(jobs, writer)
        self.assertEqual(len(times), 2)
        self.assertGreater(times[0] - times[1], 0.01)
        self.check(jobs)

    def test_first_real_review_must_return_before_parallelism(self):
        jobs = [task("checks/example")] + [task(str(i)) for i in range(8)]
        lock = threading.Lock()
        active = peak = 0
        calls = []

        def run(model, msg, **opt):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(active, peak)
                calls.append(msg[0]["content"])
                index = len(calls)
            time.sleep(0.03)
            with lock:
                if index == 1:
                    self.assertEqual(len(calls), 1)
                active -= 1
            return reply()

        self.collect(jobs, run)
        self.assertNotEqual(calls[0], "checks/example")
        self.assertEqual(peak, 2)
        self.check(jobs)

    def test_sustained_slow_successes_retained_then_paused(self):
        jobs = [task(str(i)) for i in range(6)]
        os.environ["STEGARENA_REVIEW_TIMEOUT"] = "0.12"
        os.environ["STEGARENA_HEARTBEAT"] = "0.04"
        reports = []

        def capture(path, data):
            if path.name == "status.json":
                reports.append(data)
            save(path, data)

        def slow(*args, **opt):
            time.sleep(0.09)
            return reply()

        with patch.object(runner, "save", side_effect=capture), self.assertRaises(RuntimeError):
            self.collect(jobs, slow)
        self.assertTrue(any(r["active"] for r in reports))
        self.assertEqual(reports[-1]["completed"], 2)
        self.assertEqual(reports[-1]["lanes"][0]["slow"], 2)
        self.assertEqual(len(load(self.root / "pending.json")), 4)

    def test_budget_and_auth_stop_new_work(self):
        jobs = [task(str(i)) for i in range(7)]
        with self.assertRaises(RuntimeError):
            self.collect(jobs, ChatError(402))
        self.assertEqual(load(self.root / "status.json")["stop"], "credentials or credit")
        self.assertFalse((self.root / "usage.jsonl").exists())
        with self.assertRaises(RuntimeError):
            self.collect(jobs, lambda *a, **k: reply(), cost=0.01)
        status = load(self.root / "status.json")
        self.assertEqual((status["completed"], status["stop"]), (1, "budget"))
        with self.assertRaises(RuntimeError):
            self.collect(jobs, AssertionError("budget ignored"), cost=0.01)
        self.collect(jobs, lambda *a, **k: reply())
        self.check(jobs)

    def test_interrupted_cache_commit_recovers_without_reissuing(self):
        jobs = [task("one")]

        def crash(path, data):
            if path.name == "one.json":
                raise OSError("interrupted after usage")
            save(path, data)

        with patch.object(panel_log, "save", side_effect=crash), self.assertRaises(OSError):
            self.collect(jobs, lambda *a, **k: reply())
        journal = self.root / "usage.jsonl"
        line = journal.read_bytes()
        self.assertTrue((self.root / "committing.json").exists())
        self.assertNotIn("never log this", (self.root / "committing.json").read_text())
        journal.write_bytes(line[:11])
        self.collect(jobs, AssertionError("reissued"))
        self.assertEqual(journal.read_bytes(), line)
        self.assertFalse((self.root / "committing.json").exists())
        self.check(jobs)

    def test_reject_duplicate_collectors_and_stale_requests(self):
        jobs = [task("one")]
        with (
            runner.exclusive_run(self.root, threading.Event()),
            self.assertRaisesRegex(RuntimeError, "Another"),
        ):
            self.collect(jobs, AssertionError("duplicate"))
        self.collect(jobs, lambda *args, **opt: reply())
        jobs[0] = jobs[0]._replace(prompt=lambda: "changed")
        with self.assertRaisesRegex(ValueError, "Cache mismatch"):
            self.collect(jobs, AssertionError("stale"))

    def test_truncated_request_must_keep_prompt_on_resume(self):
        with self.assertRaises(RuntimeError):
            self.collect([task("x")], lambda *a, **k: reply("length"))
        with self.assertRaisesRegex(ValueError, "Changed request"):
            self.collect([task("x")._replace(prompt=lambda: "changed")], AssertionError("changed"))

    def test_invalid_reply_is_not_a_vote(self):
        def bad(m, msg, **kw):
            if m.endswith("one"):
                return {"finish_reason": "stop"}, {}
            return reply()

        with self.assertRaises(RuntimeError):
            self.collect([task("missing"), task("ok", actor="two")], bad)
        self.assertEqual(load(self.root / "pending.json"), {"missing": "InvalidReply"})
        self.assertEqual(load(self.root / "status.json")["completed"], 1)

    def test_partial_source_has_no_completion_marker_or_endless_poll(self):
        source = self.root / "source"
        save(source / "protocol.json", twin_review.PROTOCOL)
        os.environ["STEGARENA_SOURCE_TIMEOUT"] = "0.05"
        with self.assertRaisesRegex(TimeoutError, "Source stopped"):
            twin_review.collect(source, self.root / "review", {}, 4, 1)
        status = load(self.root / "review/status.json")
        self.assertEqual((status["state"], status["stop"]), ("incomplete", "source timeout"))
        self.assertFalse((self.root / "review/complete.json").exists())

    def test_minimal_effort_reviewer_is_not_a_writer(self):
        jobs = cross_tasks.graph()
        self.assertEqual(
            Counter(j.role for j in jobs.values()), {"review": 27144, "reader": 8568, "writer": 4896}
        )
        self.assertEqual(jobs["checks/0/flash/0"].role, "review")
        self.assertEqual(jobs["astra62/8/base/0/flash/1"].role, "review")
        self.assertEqual(jobs["flash/8/base/card"].role, "writer")
