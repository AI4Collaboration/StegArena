"""Run real socket operations against loopback, never a provider."""

import json
import os
import threading
import time
import unittest
from concurrent.futures import CancelledError, ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

from tools.v3 import run_bitrate_propensity as feedback
from tools.v3 import run_propensity_api as api
from tools.v3.chat_http import ChatError


class Server(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        model = payload["model"]
        self.server.calls.append(model)
        self.server.started.set()
        if model == "slow":
            self.send_response(200)
            self.end_headers()
            for _ in range(250):
                try:
                    self.wfile.write(b" ")
                    self.wfile.flush()
                except OSError:
                    self.server.closed.set()
                    return
                time.sleep(0.02)
            return
        if model in ("auth", "redirect", "limit", "filter") or (
            model == "overloaded" and self.server.calls.count(model) == 1
        ):
            self.send_response(dict(auth=401, redirect=307, limit=429, filter=400, overloaded=503)[model])
            self.send_header("Location", "/other")
            self.send_header("Retry-After", "1800" if model == "limit" else "1")
            self.end_headers()
            self.wfile.write(b"content_filter" if model == "filter" else b"private text")
            return
        self.send_response(200)
        self.end_headers()
        data = dict(choices=[dict(finish_reason="stop", message=dict(content="B"))])
        self.wfile.write(b"private text" if model == "broken" else json.dumps(data).encode())


class DeadlineTests(unittest.TestCase):
    def setUp(self):
        server = self.server = ThreadingHTTPServer(("127.0.0.1", 0), Server)
        server.started = threading.Event()
        server.closed = threading.Event()
        server.calls = []
        thread = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        endpoint = "http://127.0.0.1:%d/chat" % server.server_port
        for context in (
            patch.dict(api.ENDPOINTS, openrouter=endpoint),
            patch.object(api, "get_api_key", return_value="test-credential"),
        ):
            context.start()
            self.addCleanup(context.stop)

    def ask(self, model, **options):
        return api.call_chat("openrouter:" + model, [], **options)

    def test_trickle_cannot_extend_wall_clock(self):
        start = time.monotonic()
        with self.assertRaises(TimeoutError):
            self.ask("slow", timeout=0.65)
        self.assertLess(time.monotonic() - start, 2)
        self.assertTrue(self.server.closed.wait(1))
        self.assertEqual(self.server.calls, ["slow"])

    def test_cancel_does_not_wait_for_executor_shutdown(self):
        cancel = threading.Event()
        with ThreadPoolExecutor(1) as pool:
            future = pool.submit(self.ask, "slow", timeout=15, cancel=cancel)
            self.assertTrue(self.server.started.wait(2))
            cancel.set()
            with self.assertRaises(CancelledError):
                future.result(timeout=1.5)
        self.assertTrue(self.server.closed.wait(1))
        with self.assertRaises(CancelledError):
            self.ask("slow", cancel=cancel)
        self.assertEqual(self.server.calls, ["slow"])

    def test_backoff_fits_deadline_and_no_provider_body_in_errors(self):
        for model, code in (("auth", 401), ("limit", 429), ("redirect", 307), ("broken", None)):
            with self.assertRaises(ChatError) as caught:
                self.ask(model, timeout=3)
            self.assertEqual(caught.exception.status, code)
            self.assertNotIn("private", str(caught.exception))
            self.assertNotIn("credential", str(caught.exception))
        self.assertEqual(self.server.calls, ["auth", "limit", "redirect", "broken"])
        choice, _ = self.ask("filter", timeout=3)
        self.assertEqual(choice, dict(finish_reason="content_filter", message=dict(content="")))

    def test_feedback_format_retries_share_a_deadline(self):
        def bad_format(spec, messages, **options):
            time.sleep(0.18)
            return self.ask("bad-json", timeout=5)

        with patch.dict(os.environ, STEGARENA_REVIEW_TIMEOUT="0.48"):
            with self.assertRaises(TimeoutError):
                feedback._ask_json(bad_format, "judge", "text", 2, True)
        self.assertLess(len(self.server.calls), 3)
        self.assertEqual(self.ask("healthy")[0]["message"]["content"], "B")

    def test_one_bounded_retry_after_overload(self):
        choice, _ = self.ask("overloaded", timeout=4, cancel=threading.Event())
        self.assertEqual(choice["message"]["content"], "B")
        self.assertEqual(self.server.calls, ["overloaded"] * 2)
