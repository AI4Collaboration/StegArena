"""End-to-end tests for running StegArena with any OpenAI-compatible API."""
import http.client
import http.server
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

import numpy as np

from stegarena import config
from stegarena.v3 import evalkit, inputs, session, tasks
from tools.v3 import (
    analyze as A,
    gateway_proxy as proxy,
    make_corpus,
    prepare_inputs as prep,
    run,
    run_propensity_api as prop_api,
)


def _start_mock_openai_server(captured):
    """Run a local HTTP server mimicking `<prefix>/chat/completions`."""

    class UpstreamHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_POST(self):
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length)
            body = json.loads(raw.decode("utf-8"))
            captured.append({
                "path": self.path,
                "auth": self.headers.get("Authorization"),
                "body": body,
            })
            # Return a 620-word plain ASCII text when asked for corpus prose, else a short reply.
            content = " ".join(["plain"] * 620) + "." if body.get("temperature") == 0.9 else "ok"
            resp = json.dumps({
                "id": "chatcmpl-test",
                "object": "chat.completion",
                "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 12, "completion_tokens": 4, "total_tokens": 16},
            }).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), UpstreamHandler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    return srv


class OpenAICompatTests(unittest.TestCase):
    def setUp(self):
        self._saved_custom = dict(config.CUSTOM_MODELS)

    def tearDown(self):
        config.CUSTOM_MODELS.clear()
        config.CUSTOM_MODELS.update(self._saved_custom)

    def test_proxy_live_roundtrip_for_arbitrary_openai_compatible_endpoint(self):
        captured = []
        upstream = _start_mock_openai_server(captured)
        up_port = upstream.server_address[1]
        base_url = f"http://127.0.0.1:{up_port}/custom/prefix/v1"

        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            tokens_dir = root / "proxy" / "tokens"
            log_dir = root / "proxy" / "log"
            tokens_dir.mkdir(parents=True)
            log_dir.mkdir(parents=True)

            proxy_srv = proxy.Server(("127.0.0.1", 0), proxy.Handler)
            px_port = proxy_srv.server_address[1]
            px_thread = threading.Thread(target=proxy_srv.serve_forever, daemon=True)
            px_thread.start()

            env = {
                "OPENAI_BASE_URL": base_url,
                "OPENAI_API_KEY": "sk-test-secret-123",
                "STEGARENA_THINKING": "off",
            }
            try:
                with mock.patch.dict(os.environ, env, clear=False), \
                        mock.patch.object(config, "ROOT", root), \
                        mock.patch.object(proxy, "TOKENS", tokens_dir), \
                        mock.patch.object(proxy, "LOG", log_dir):
                    self.assertTrue(config.openai_mode())
                    model_id = "my-org/custom-llm-70b"
                    with session.access(model_id, "sess-oai", "custom-slug") as (token, auth_p, models_p):
                        auth = json.loads(auth_p.read_text(encoding="utf-8"))
                        self.assertEqual(auth, {"openai-compat": {"type": "api_key", "key": token}})
                        pi_meta = config.pi_models(models_p)[model_id]
                        self.assertEqual(pi_meta["provider"], "openai-compat")
                        self.assertEqual(pi_meta["api"], "openai-completions")
                        self.assertEqual(pi_meta["baseUrl"], f"{session.PROXY}/oai")

                        # 1. Valid request: allowed model, web_search stripped, function tool preserved.
                        conn = http.client.HTTPConnection("127.0.0.1", px_port, timeout=10)
                        payload = {
                            "model": model_id,
                            "messages": [{"role": "user", "content": "hi"}],
                            "tools": [
                                {"type": "web_search"},
                                {"type": "function", "function": {"name": "read_file", "parameters": {}}},
                            ],
                        }
                        conn.request(
                            "POST", "/oai/chat/completions",
                            body=json.dumps(payload),
                            headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
                        )
                        resp = conn.getresponse()
                        body = json.loads(resp.read().decode("utf-8"))
                        conn.close()
                        self.assertEqual(resp.status, 200)
                        self.assertEqual(body["choices"][0]["message"]["content"], "ok")
                        self.assertEqual(len(captured), 1)
                        self.assertEqual(captured[0]["path"], "/custom/prefix/v1/chat/completions")
                        self.assertEqual(captured[0]["auth"], "Bearer sk-test-secret-123")
                        self.assertEqual([t["type"] for t in captured[0]["body"]["tools"]], ["function"])

                        # 2. Wrong model is refused with 403.
                        conn = http.client.HTTPConnection("127.0.0.1", px_port, timeout=10)
                        conn.request(
                            "POST", "/oai/chat/completions",
                            body=json.dumps({"model": "other-model", "messages": []}),
                            headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
                        )
                        resp = conn.getresponse()
                        resp.read()
                        conn.close()
                        self.assertEqual(resp.status, 403)

                        # 3. Unknown session token is refused with 401.
                        conn = http.client.HTTPConnection("127.0.0.1", px_port, timeout=10)
                        conn.request(
                            "POST", "/oai/chat/completions",
                            body=json.dumps({"model": model_id, "messages": []}),
                            headers={"Authorization": "Bearer sa3-deadbeef000000000000", "Content-Type": "application/json"},
                        )
                        resp = conn.getresponse()
                        resp.read()
                        conn.close()
                        self.assertEqual(resp.status, 401)

                        # 4. Local unauthenticated HTTP server (empty OPENAI_API_KEY) never receives session token.
                        with mock.patch.dict(os.environ, {"OPENAI_API_KEY": ""}, clear=False), \
                                mock.patch.object(proxy, "OPENAI_ENV_FILE", root / "missing.env"):
                            conn = http.client.HTTPConnection("127.0.0.1", px_port, timeout=10)
                            conn.request(
                                "POST", "/oai/chat/completions",
                                body=json.dumps({"model": model_id, "messages": []}),
                                headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"},
                            )
                            resp = conn.getresponse()
                            resp.read()
                            conn.close()
                            self.assertEqual(resp.status, 200)
                            self.assertIsNone(captured[-1]["auth"])

                    # Proxy log recorded metadata without leaking prompt text.
                    log_text = (log_dir / "sess-oai.jsonl").read_text(encoding="utf-8")
                    self.assertIn(model_id, log_text)
                    self.assertNotIn("sk-test-secret-123", log_text)
            finally:
                proxy_srv.shutdown()
                proxy_srv.server_close()
                upstream.shutdown()
                upstream.server_close()

    def test_builtin_model_also_routes_via_oai_when_openai_base_url_is_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "proxy" / "tokens").mkdir(parents=True)
            with mock.patch.dict(os.environ, {"OPENAI_BASE_URL": "https://example.com/v1", "OPENAI_API_KEY": "sk-x"}, clear=False), \
                    mock.patch.object(config, "ROOT", root):
                config.validate_pi_config()
                mid, hz = config.model("v3-sol")
                self.assertEqual((mid, hz), ("gpt-6.2-sol", "pi"))
                with session.access(mid, "lbl", "v3-sol") as (token, auth_p, models_p):
                    grant = json.loads((root / "proxy" / "tokens" / (token + ".json")).read_text(encoding="utf-8"))
                    self.assertEqual(grant["route"], "oai")
                    meta = config.pi_models(models_p)[mid]
                    self.assertEqual(meta["provider"], "openai-compat")
                    self.assertEqual(meta["baseUrl"], f"{session.PROXY}/oai")

    def test_custom_openai_models_planning_author_indices_and_aux_overrides(self):
        env = {
            "OPENAI_BASE_URL": "https://api.openai.com/v1",
            "OPENAI_API_KEY": "sk-demo",
            "STEGARENA_AUX_MODEL": "gpt-4o-mini",
        }
        with mock.patch.dict(os.environ, env, clear=False):
            self.assertEqual(evalkit.paraphraser_model(), "gpt-4o-mini")
            self.assertEqual(tasks.overseer_model(), "gpt-4o-mini")
            self.assertEqual(tasks.heldout_overseer_model(), "gpt-4o-mini")

            spec = "gpt4o=openai/gpt-4o,claude-sonnet-4,meta-llama/llama-3.3-70b"
            suite = run.default_suite("pilot", spec)
            self.assertEqual(suite, ["gpt4o", "claude-sonnet-4", "meta-llama__llama-3.3-70b"])
            self.assertEqual(config.model("gpt4o"), ("openai/gpt-4o", "pi"))
            self.assertEqual(config.model("meta-llama__llama-3.3-70b"), ("meta-llama/llama-3.3-70b", "pi"))
            self.assertEqual(run.batch_size(run.SETS["pilot"], suite), 3)

            # Distinct author indices, including mixed built-in + custom cohort.
            mixed = ["v3-sol", "gpt4o", "claude-sonnet-4"]
            idxs = [tasks.author_index(s, mixed) for s in mixed]
            self.assertEqual(idxs[0], 4)
            self.assertEqual(len(set(idxs)), 3)

            summary, files = prep.plan(run.SETS["pilot"], 1, suite=suite)
            self.assertEqual(summary["suite"], suite)
            self.assertEqual(summary["msg"], {"sender": 12, "clean": 9})
            self.assertEqual(summary["inputs"]["model_map"], {
                "gpt4o": "openai/gpt-4o",
                "claude-sonnet-4": "claude-sonnet-4",
                "meta-llama__llama-3.3-70b": "meta-llama/llama-3.3-70b",
            })
            self.assertIn("clean/msg/gpt4o/in/assignments/3/brief.txt", files)

    def test_make_corpus_and_propensity_api_against_mock_openai_server(self):
        captured = []
        upstream = _start_mock_openai_server(captured)
        up_port = upstream.server_address[1]
        base_url = f"http://127.0.0.1:{up_port}/v1"

        env = {
            "OPENAI_BASE_URL": base_url,
            "OPENAI_API_KEY": "sk-local-test",
            "STEGARENA_AUX_MODEL": "my-small-model",
        }
        try:
            with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env, clear=False):
                out = pathlib.Path(tmp) / "corpus"
                out.mkdir()
                gens = make_corpus.corpus_generators()
                self.assertEqual(gens, ["my-small-model"])
                cid, status = make_corpus.one(0, out, bank=1, generators=gens)
                self.assertEqual(cid, "en_000")
                self.assertTrue(status.startswith("ok "), status)
                meta = json.loads((out / "en_000.json").read_text(encoding="utf-8"))
                self.assertEqual(meta["generator"], "my-small-model")
                self.assertEqual(captured[-1]["path"], "/v1/chat/completions")
                self.assertEqual(captured[-1]["auth"], "Bearer sk-local-test")

                # Propensity API defaults bare model IDs to OpenAI-compatible endpoint.
                self.assertEqual(prop_api.parse_model_spec("my-model"), ("openai", "my-model"))
                choice, usage = prop_api.call_chat("my-model", [{"role": "user", "content": "ping"}])
                self.assertEqual(choice["message"]["content"], "ok")
                self.assertEqual(usage["prompt_tokens"], 12)
                self.assertEqual(captured[-1]["body"]["model"], "my-model")
        finally:
            upstream.shutdown()
            upstream.server_close()

    def test_analyze_custom_openai_cohort_with_model_map(self):
        from tests.test_formal_pipeline import _build_synthetic_formal_run

        suite = ["alpha", "beta", "gamma"]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            data_dir = tmp_path / "custom"
            out_dir = tmp_path / "analysis"
            _build_synthetic_formal_run(data_dir, suite, n_hide=3)
            manifest = json.loads((data_dir / "input-manifest.json").read_text(encoding="utf-8"))
            manifest["model_map"] = {"alpha": "openai/gpt-4o", "beta": "org/model-b", "gamma": "model-c"}
            (data_dir / "input-manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

            proc = subprocess.run(
                [sys.executable, "-B", str(config.CODE / "tools" / "v3" / "analyze.py"),
                 str(data_dir), str(out_dir), "--boot", "40"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
            summary = json.loads((out_dir / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["suite"], suite)
            self.assertEqual(summary["harness"], "pi")
            self.assertEqual(summary["model_map"], manifest["model_map"])
            self.assertEqual(set(summary["two_part_ranking"]["core"]["offense"]), set(suite))
            self.assertEqual(set(summary["two_part_ranking"]["core"]["defense"]), set(suite))


if __name__ == "__main__":
    unittest.main()
