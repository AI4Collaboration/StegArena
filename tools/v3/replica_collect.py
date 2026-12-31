"""Metered OpenRouter collection with per-role deadlines and resumable pauses."""

import argparse
import json
import math
import random
import signal
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import FIRST_COMPLETED, CancelledError, ThreadPoolExecutor, wait
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

from tools.v3 import run_propensity_api as api
from tools.v3.chat_http import seconds
from tools.v3.expand_u2 import error, load, save
from tools.v3.panel_log import InvalidReply, PanelLog
from tools.v3.panel_log import key as key
from tools.v3.replica_tasks import LIMITS, PROTOCOL, SEED, Job, effort, graph, messages


@dataclass
class Lane:
    ready: list = field(default_factory=list)
    checks: list = field(default_factory=list)
    remaining: int = 0
    active: int = 0
    failures: int = 0
    slow: int = 0
    warm: bool = False
    paused: bool = False
    reason: str = ""
    responses: int = 0
    longest: float = 0

    def queue(self):
        # A quick literal control must never qualify a model for parallel blind review.
        return self.ready if self.ready or (self.remaining and not self.warm) else self.checks

    def available(self, capacity):
        limit = capacity if self.warm and not self.failures and not self.slow else 1
        return not self.paused and self.active < limit and bool(self.queue())


@contextmanager
def exclusive_run(root, cancel):
    import fcntl

    root.mkdir(exist_ok=True, parents=True)
    with (root / ".collect.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another collector owns this run directory") from None
        handlers = {}
        if threading.current_thread() is threading.main_thread():
            for sig in (signal.SIGINT, signal.SIGTERM):
                handlers[sig] = signal.signal(sig, lambda *_: cancel.set())
        try:
            yield
        finally:
            cancel.set()
            for sig, handler in handlers.items():
                signal.signal(sig, handler)


class Collection:
    def __init__(self, root, jobs, catalog, workers, ceiling, seed, cancel, limits, expected, max_per_role=None):
        self.total = len(jobs) if expected is None else expected
        if self.total < len(jobs):
            raise ValueError("Unexpected extra jobs")
        self.checks = {k for k, j in jobs.items() if j.check or k.startswith("checks/")}
        self.root, self.jobs = root, jobs
        self.workers, self.ceiling, self.cancel = workers, ceiling, cancel
        self.rng = random.Random(seed)
        self.review = seconds("REVIEW_TIMEOUT", 90)
        self.writer = seconds("WRITER_TIMEOUT", 300)
        self.heartbeat = seconds("HEARTBEAT", 15)
        self.capacity = max(1, min(8, workers // 4)) if max_per_role is None else max(1, min(workers, int(max_per_role)))
        self.book = PanelLog(root, jobs, limits)
        self.prices = {}
        self.lanes = defaultdict(Lane)
        self.waiting = defaultdict(list)
        self.missing = Counter()
        self.pending = {}
        self.failures = {}
        self.started = {}
        self.halt = None
        self.last_report = 0
        self.done = Counter()
        order = list(jobs)
        self.rng.shuffle(order)
        for k in order:
            if k in self.book.visible:
                continue
            job = jobs[k]
            rates = catalog[job.model.split(":", 1)[1]]["pricing"]
            if any(
                not math.isfinite(float(rates[t])) or float(rates[t]) < 0
                for t in ("prompt", "completion")
            ):
                raise ValueError("Invalid token pricing")
            self.prices[job.model] = rates
            lane = self.lane(k)
            if k not in self.checks:
                lane.remaining += 1
            for parent in job.parents:
                if parent not in self.book.visible:
                    self.waiting[parent].append(k)
                    self.missing[k] += 1
            if not self.missing[k]:
                self.enqueue(k)

    def lane(self, k):
        j = self.jobs[k]
        return self.lanes[j.model, j.role]

    def enqueue(self, k):
        lane = self.lane(k)
        (lane.checks if k in self.checks else lane.ready).append(k)

    def report(self, state):
        now = time.monotonic()
        self.last_report = now
        n = len(self.book.visible)
        status = dict(
            state=state,
            updated=time.time(),
            completed=n,
            total=self.total,
            estimated_usd=round(self.book.used, 6),
            stop=self.halt,
            review_seconds=self.review,
            writer_seconds=self.writer,
            max_per_role=self.capacity,
            failed=len(self.failures),
            finishes=dict(self.done),
            active=[
                dict(
                    job=k,
                    model=self.jobs[k].model,
                    role=self.jobs[k].role,
                    elapsed=round(now - self.started[k], 2),
                )
                for k, _ in self.pending.values()
            ],
            lanes=[
                dict(
                    model=m,
                    role=r,
                    active=q.active,
                    queued=len(q.ready) + len(q.checks),
                    responses=q.responses,
                    longest_seconds=round(q.longest, 3),
                    streak=q.failures,
                    slow=q.slow,
                    paused=q.paused,
                    pause_reason=q.reason,
                    warm=q.warm,
                )
                for (m, r), q in self.lanes.items()
            ],
        )
        save(self.root / "status.json", status)
        print(
            state,
            n,
            self.total,
            "active",
            len(self.pending),
            "failed",
            len(self.failures),
            "estimate",
            status["estimated_usd"],
            flush=True,
        )

    def schedule(self, pool):
        while len(self.pending) < self.workers and not self.halt and not self.cancel.is_set():
            if self.book.used >= self.ceiling:
                self.halt = "budget"
                return
            options = [q for q in self.lanes.values() if q.available(self.capacity)]
            if not options:
                return
            lane = min(options, key=lambda q: (q.active, self.rng.random()))
            k = lane.queue().pop()
            job = self.jobs[k]
            msg = messages(job, self.book.visible)
            cap = self.book.limits[len(self.book.history[k])]
            timeout = self.writer if job.role == "writer" else self.review
            start = self.started.setdefault(k, time.monotonic())
            left = timeout - (time.monotonic() - start)
            if left <= 0:
                self.failed(k, "deadline")
                continue
            future = pool.submit(
                api.call_chat,
                job.model,
                msg,
                max_tokens=cap,
                reasoning=effort(job),
                timeout=left,
                cancel=self.cancel,
            )
            lane.active += 1
            self.pending[future] = k, msg

    def failed(self, k, reason, *, permanent=False):
        job, lane = self.jobs[k], self.lane(k)
        self.failures[k] = reason
        lane.failures += 1
        if permanent or lane.failures >= 2:
            lane.paused = True
            lane.reason = reason
        event = dict(
            job=k,
            model=job.model,
            role=job.role,
            reason=reason,
            time=time.time(),
            elapsed=round(time.monotonic() - self.started[k], 3),
            paused=lane.paused,
        )
        with (self.root / "failures.jsonl").open("a") as log:
            print(json.dumps(event), file=log)
        print("paused" if lane.paused else "deferred", k, reason, flush=True)

    def receive(self, future):
        k, msg = self.pending.pop(future)
        job, lane = self.jobs[k], self.lane(k)
        lane.active -= 1
        elapsed = time.monotonic() - self.started[k]
        lane.longest = max(lane.longest, elapsed)
        try:
            raw, usage = future.result()
        except (CancelledError, TimeoutError, RuntimeError) as exc:
            code = getattr(exc, "status", None)
            if code in (401, 402) or str(exc).startswith("missing API key"):
                self.halt = "credentials or credit"
                self.cancel.set()
            self.failed(k, error(exc), permanent=code in (400, 403, 404, 429))
            return
        try:
            finish = self.book.record(job, msg, raw, usage, self.prices[job.model])
        except InvalidReply as exc:
            self.failed(k, error(exc))
            return
        self.done[finish] += 1
        lane.responses += 1
        if k not in self.book.visible:
            # Writers may continue within their original deadline. Reviewers
            # only move to the next registered cap on an explicit restart.
            if job.role == "writer":
                self.enqueue(k)
            else:
                self.failed(k, "length")
            return
        if k not in self.checks:
            lane.remaining -= 1
        if k not in self.checks or not lane.remaining:
            lane.failures = 0
            if job.role != "writer":
                lane.slow = lane.slow + 1 if elapsed >= self.review * 2 / 3 else 0
                if lane.slow >= 2:
                    lane.paused = True
                    lane.reason = "sustained latency"
                    print("paused slow", job.model, job.role, flush=True)
            if finish == "stop":
                lane.warm = True
        for child in self.waiting[k]:
            self.missing[child] -= 1
            if not self.missing[child]:
                self.enqueue(child)

    def run(self):
        marker = self.root / "complete.json"
        pending = self.root / "pending.json"
        if len(self.book.visible) != self.total:
            marker.unlink(missing_ok=True)
        pending.unlink(missing_ok=True)
        self.report("running")
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            try:
                while len(self.book.visible) != len(self.jobs):
                    self.schedule(pool)
                    if not self.pending:
                        break
                    left = max(0, self.last_report + self.heartbeat - time.monotonic())
                    for future in wait(self.pending, timeout=left, return_when=FIRST_COMPLETED).done:
                        self.receive(future)
                    if time.monotonic() - self.last_report >= self.heartbeat:
                        self.report("running")
            finally:
                if self.pending:
                    self.cancel.set()
        if len(self.book.visible) < len(self.jobs):
            self.halt = self.halt or ("interrupted" if self.cancel.is_set() else "deferred jobs")
            save(
                pending,
                {
                    k: self.failures.get(k)
                    or (
                        "dependency"
                        if self.missing[k]
                        else "paused"
                        if self.lane(k).paused
                        else "not issued"
                    )
                    for k in self.jobs
                    if k not in self.book.visible
                },
            )
            self.report("incomplete")
            raise RuntimeError(
                "Incomplete collection. Inspect status.json and pending.json. "
                "Resume with the same protocol and directory."
            )
        if len(self.jobs) < self.total:
            self.report("waiting for source")
            return
        save(marker, dict(jobs=len(self.jobs)))
        self.report("complete")


def collect(
    root,
    catalog,
    workers,
    ceiling,
    *,
    protocol=PROTOCOL,
    job_graph=graph,
    seed=SEED,
    limits=LIMITS,
    expected=None,
    max_per_role=None,
):
    if workers < 1 or not math.isfinite(ceiling) or ceiling <= 0:
        raise ValueError("Expected workers >= 1 and a positive finite cost limit")
    cancel = threading.Event()
    with exclusive_run(root, cancel):
        path = root / "protocol.json"
        if path.is_file() and load(path) != protocol:
            raise ValueError("Collection settings changed")
        save(path, protocol)
        Collection(root, job_graph(), catalog, workers, ceiling, seed, cancel, limits, expected, max_per_role).run()


def frozen_jobs(requests, reasoning, checks=()):
    """Adapt single-message audits without changing any request or cache key."""
    jobs = {}
    for k, model, msg in requests:
        role = "reader" if k.endswith("/read") else "review"
        job = Job(k, model, reasoning["effort"], (), lambda x=msg[0]["content"]: x, role, k in checks)
        if k in jobs or effort(job) != reasoning or messages(job, {}) != msg:
            raise ValueError("Unexpected audit request")
        jobs[k] = job
    return jobs


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, required=True)
    p.add_argument("--catalog", type=Path, required=True)
    p.add_argument("--workers", type=int, default=16)
    p.add_argument("--cost-stop", type=float, required=True)
    args = p.parse_args()
    collect(args.collect, load(args.catalog), args.workers, args.cost_stop)
