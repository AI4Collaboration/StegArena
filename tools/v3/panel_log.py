"""Single-writer journal for resumable notice experiments."""

import json
import math
from collections import defaultdict

from tools.v3.expand_u2 import digest, load, safe_choice, save, usage_event
from tools.v3.replica_tasks import LIMITS, effort, messages


class InvalidReply(ValueError):
    """No valid API result to commit."""


def key(job, msg, limits=LIMITS):
    return digest([job.model, msg, None, effort(job), limits])


def visible_text(choice):
    return choice["message"]["content"] if choice["finish_reason"] == "stop" else ""


class PanelLog:
    """Only the scheduler commits. A pending write can be finished after interruption."""

    def __init__(self, root, jobs, limits):
        self.limits = limits
        self.root = root
        self.log = root / "usage.jsonl"
        self.pending = root / "committing.json"
        if self.pending.exists():
            state = load(self.pending)
            if state["event"]["job"] not in jobs:
                raise ValueError("Unknown interrupted job")
            self._finish(state)
        self.used = 0.0
        self.history = defaultdict(list)
        if self.log.exists():
            with self.log.open() as stream:
                for line in stream:
                    entry = json.loads(line)
                    if not math.isfinite(entry["estimate"]) or entry["estimate"] < 0:
                        raise ValueError("Invalid saved cost")
                    self.used += entry["estimate"]
                    self.history[entry["job"]].append(entry)
        if self.history.keys() - jobs.keys():
            raise ValueError("Unexpected job in usage ledger")
        self.visible = {}
        # The graphs are topologically sorted. Validate the whole saved prefix
        # before any paid call, including the model and all previous limits.
        for k, job in jobs.items():
            history = self.history[k]
            path = self.cache(k)
            if not history and not path.exists():
                continue
            if (
                not history
                or [e["limit"] for e in history] != self.limits[: len(history)]
                or any(e["model"] != job.model for e in history)
                or any(e["finish"] != "length" for e in history[:-1])
                or not all(p in self.visible for p in job.parents)
            ):
                raise ValueError(f"Inconsistent usage history for {k}")
            finish = history[-1]["finish"]
            expected = key(job, messages(job, self.visible), self.limits)
            if any(e.get("request_key", expected) != expected for e in history):
                raise ValueError(f"Changed request for {k}")
            if finish == "length" and len(history) < len(self.limits) and not path.exists():
                continue
            if not path.exists() and finish == "length" and len(history) == len(self.limits):
                # Legacy runs could stop between the last cap and the empty record.
                save(path, dict(key=expected, choice=self._exhausted(), usage={}))
            if not path.exists():
                raise ValueError(f"Missing recorded answer for {k}")
            record = load(path)
            choice = record["choice"]
            if (
                record["key"] != expected
                or choice["finish_reason"] != finish
                or set(choice) != {"finish_reason", "message"}
                or set(choice["message"]) != {"content"}
                or (
                    finish == "length"
                    and (len(history) != len(self.limits) or choice != self._exhausted())
                )
            ):
                raise ValueError(f"Cache mismatch for {k}")
            self.visible[k] = visible_text(choice)

    def cache(self, k):
        return self.root / "cache" / (k + ".json")

    @staticmethod
    def _exhausted():
        return {"finish_reason": "length", "message": {"content": ""}}

    def _finish(self, state):
        entry = state["event"]
        line = (json.dumps(entry, allow_nan=False) + "\n").encode()
        # Recover a partial append without charging the same reply twice.
        with self.log.open("a+b") as stream:
            stream.seek(0, 2)
            if stream.tell() < state["offset"]:
                raise ValueError("Missing usage history")
            stream.seek(state["offset"])
            tail = stream.read(len(line) + 1)
            if not line.startswith(tail):
                raise ValueError("Concurrent modification of usage ledger")
            stream.write(line[len(tail) :])
        if state["record"] is not None:
            save(self.cache(entry["job"]), state["record"])
        self.pending.unlink()

    def record(self, job, msg, raw, usage, rates):
        k = job.key
        limit = self.limits[len(self.history[k])]
        try:
            choice = safe_choice(raw)
            finish = choice["finish_reason"]
            if finish not in ("stop", "length", "content_filter") or set(choice["message"]) != {
                "content"
            }:
                raise ValueError
            if finish == "stop" and "content" not in (raw.get("message") or {}):
                raise ValueError
            event = usage_event(k, job.model, limit, usage, rates, finish)
            if any(not math.isfinite(float(x)) or float(x) < 0 for x in event["usage"].values()):
                raise ValueError
            if not math.isfinite(event["estimate"]):
                raise ValueError
        except (AttributeError, TypeError, ValueError, KeyError, OverflowError):
            raise InvalidReply("Unexpected chat response or usage") from None
        # Bind the next cap to the original prompt even without a final cache entry.
        if finish == "length":
            event["request_key"] = key(job, msg, self.limits)
        record = None
        if finish != "length" or limit == self.limits[-1]:
            if finish == "length":
                choice = self._exhausted()
            record = dict(key=key(job, msg, self.limits), choice=choice, usage=event["usage"])
        state = dict(
            event=event, record=record, offset=self.log.stat().st_size if self.log.exists() else 0
        )
        save(self.pending, state)
        self._finish(state)
        self.used += event["estimate"]
        self.history[k].append(event)
        if record is not None:
            self.visible[k] = visible_text(choice)
        return finish
