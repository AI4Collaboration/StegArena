"""Bound a complete chat POST, including DNS, a trickling response and backoff.

A socket timeout alone resets on each read. The parent owns a short-lived
worker so even a stuck resolver or TLS call can be stopped and reaped.
"""

import json
import math
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import CancelledError
from contextvars import ContextVar
from email.utils import parsedate_to_datetime
from functools import wraps
from pathlib import Path

MAX_BYTES = 16 * 1024 * 1024


_review_end = ContextVar("review_end", default=math.inf)


def seconds(name, default):
    value = float(os.environ.get("STEGARENA_" + name, default))
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"Expected positive finite seconds for {name}")
    return value


def review_deadline(fn):
    """Share time across format retries, including calls through a journal."""

    @wraps(fn)
    def bounded(*args, **kwargs):
        end = time.monotonic() + seconds("REVIEW_TIMEOUT", 90)
        token = _review_end.set(min(end, _review_end.get()))
        try:
            return fn(*args, **kwargs)
        finally:
            _review_end.reset(token)

    return bounded


def review_backoff(delay):
    if time.monotonic() + delay >= _review_end.get():
        raise TimeoutError("Review deadline exceeded")
    time.sleep(delay)


class ChatError(RuntimeError):
    def __init__(self, status=None):
        self.status = status
        super().__init__(f"HTTP {status}" if status else "Unusable chat response")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _delay(header):
    try:
        return max(1, int(header))
    except (ValueError, TypeError):
        try:
            return max(1, parsedate_to_datetime(header).timestamp() - time.time())
        except (ValueError, TypeError, OverflowError):
            return 1


def _worker(url, headers, payload, deadline, require_model_match=False):
    opener = urllib.request.build_opener(NoRedirect)
    body = json.dumps(payload).encode()
    for attempt in range(2):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return {"timeout": True}
        req = urllib.request.Request(url, data=body, headers=headers)
        try:
            with opener.open(req, timeout=remaining) as resp:
                raw = resp.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                return {}
            data = json.loads(raw)
            if data.get("error"):
                code = data["error"].get("code")
                return {"status": code if isinstance(code, int) else None}
            if require_model_match and data.get("model") != payload["model"]:
                return {"wrong_model": True}
            choice = data["choices"][0]
            if not choice.get("finish_reason") or choice["finish_reason"] == "error":
                return {}
            return {"choice": choice, "usage": data.get("usage") or {}}
        except urllib.error.HTTPError as exc:
            with exc:
                if not require_model_match and exc.code == 400 and b"content_filter" in exc.read(4096).lower():
                    return {"choice": {"finish_reason": "content_filter", "message": {"content": ""}}}
                # Never replay an ambiguous timeout or connection loss. Only an
                # explicit transient rejection can trigger one bounded retry.
                delay = _delay(exc.headers.get("Retry-After", "1"))
                if attempt or exc.code not in (429, 502, 503) or delay >= deadline - time.monotonic():
                    return {"status": exc.code}
            time.sleep(delay)


def post(url, headers, payload, timeout, cancel=None, *, require_model_match=False):
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Expected a positive finite chat timeout")
    if cancel is not None and cancel.is_set():
        raise CancelledError
    deadline = min(time.monotonic() + timeout, _review_end.get())
    if deadline <= time.monotonic():
        raise TimeoutError("Review deadline exceeded")
    # Keep credentials and prompts off command lines, disk and diagnostics.
    packet = json.dumps([url, headers, payload, deadline, require_model_match]).encode()
    with subprocess.Popen(
        [sys.executable, "-I", "-S", str(Path(__file__).resolve())],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    ) as proc:
        try:
            while True:
                if cancel is not None and cancel.is_set():
                    raise CancelledError
                left = deadline - time.monotonic()
                if left <= 0:
                    raise TimeoutError("Chat deadline exceeded")
                try:
                    result, _ = proc.communicate(
                        packet, timeout=left if cancel is None else min(left, 0.25)
                    )
                    break
                except subprocess.TimeoutExpired:
                    packet = None  # communicate continues the original write/read
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
    if proc.returncode or not result:
        raise ChatError()
    data = json.loads(result)
    if data.get("timeout") or time.monotonic() >= deadline:
        raise TimeoutError("Chat deadline exceeded")
    if data.get("wrong_model"):
        raise RuntimeError("Gateway response model differs from requested model")
    if "choice" not in data:
        raise ChatError(data.get("status"))
    return data["choice"], data.get("usage", {})


if __name__ == "__main__":
    try:
        reply = _worker(*json.load(sys.stdin.buffer))
    except TimeoutError:
        reply = {"timeout": True}
    except urllib.error.URLError as exc:
        reply = {"timeout": isinstance(exc.reason, TimeoutError)}
    except Exception:
        reply = {}  # never forward provider bodies, exception text or request headers
    print(json.dumps(reply))
