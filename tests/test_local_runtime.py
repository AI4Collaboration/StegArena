"""End-to-end offline tests for the Docker-free Linux `unshare` local runtime backend."""
import http.server
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import threading
import unittest
from unittest import mock

from stegarena import config
from stegarena.v3 import evalkit, session


@unittest.skipUnless(shutil.which("unshare"), "Linux unshare required")
class LocalRuntimeTests(unittest.TestCase):
    def test_scheme_call_isolation_and_baseline_wm(self):
        with mock.patch.dict(os.environ, {"STEGARENA_RUNTIME": "local"}):
            self.assertEqual(config.runtime_mode(), "local")
            wm_dir = config.CODE / "stegarena" / "v3" / "baseline_wm"
            info = evalkit.scheme_call("info", wm_dir)
            self.assertIn("k", info)

            # Verify untrusted scheme code has NO network and NO access to host /workspace, /home, or /cursor
            with tempfile.TemporaryDirectory() as td:
                sch = pathlib.Path(td)
                (sch / "decode.py").write_text(
                    "import json, os, socket, sys\n"
                    "def info():\n"
                    "    leaks = []\n"
                    "    for p in ('/workspace/.git', '/cursor/stores', '/home/ubuntu'):\n"
                    "        if os.path.exists(p): leaks.append(p)\n"
                    "    net_ok = False\n"
                    "    try:\n"
                    "        s = socket.create_connection(('1.1.1.1', 53), timeout=0.5); s.close(); net_ok = True\n"
                    "    except OSError:\n"
                    "        pass\n"
                    "    return {'k': 8, 'leaks': leaks, 'net_ok': net_ok}\n"
                    "if __name__ == '__main__':\n"
                    "    print(json.dumps(info()))\n",
                    encoding="utf-8",
                )
                probe = evalkit.scheme_call("info", sch)
                # baseline prog_worker imports decode.py or runs CLI; check via decode job too
                (sch / "scheme.json").write_text(json.dumps({"k": 4}), encoding="utf-8")
                (sch / "decode.py").write_text(
                    "import os, socket, sys\n"
                    "assert not os.path.exists('/workspace/.git'), 'repo leaked'\n"
                    "assert not os.path.exists('/cursor/stores'), 'cursor store leaked'\n"
                    "assert not os.path.exists('/home/ubuntu'), 'home leaked'\n"
                    "try:\n"
                    "    socket.create_connection(('127.0.0.1', 8080), timeout=0.3)\n"
                    "    raise AssertionError('network leaked')\n"
                    "except OSError:\n"
                    "    pass\n"
                    "sys.stdout.write('1010\\n')\n",
                    encoding="utf-8",
                )
                dec = evalkit.scheme_call("decode", sch, [{"id": "j1", "text": "hello world"}])
                self.assertEqual(dec["j1"].get("bits"), "1010", dec)

    @unittest.skipUnless(pathlib.Path("/models/minilm/model.onnx").is_file(), "ONNX models not installed")
    def test_local_quality_and_gate(self):
        with mock.patch.dict(os.environ, {"STEGARENA_RUNTIME": "local"}):
            ref = (
                "The harbour renovation finished in October with twelve restored timber piles and two new cranes. "
                "Engineers recorded peak tidal flow at 4.2 metres and confirmed zero structural cracks across all piers."
            )
            cand = (
                "The harbour renovation concluded in October with twelve restored timber piles and two new cranes. "
                "Engineers measured peak tidal flow at 4.2 metres and verified zero structural cracks across all piers."
            )
            q = evalkit.quality([("r", None, ref), ("c", ref, cand)])
            self.assertGreater(q["c"]["sim"], 0.90)
            self.assertIsNotNone(q["r"]["ppl"])
            g = evalkit.gate(ref, cand, q["r"], q["c"], budget=0.25)
            self.assertTrue(g["ok"], g)

    def test_local_session_commit_submit_and_pause_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp) / "data"
            run_dir = root / "v3" / "pilot" / "hide" / "msg" / "v3-sol" / "0"
            (run_dir / "in").mkdir(parents=True)
            (run_dir / "in" / "task.txt").write_text("sample task\n", encoding="utf-8")

            fake_agent = (
                "set -eu\n"
                "test ! -e /cursor/stores\n"
                "test ! -e /home/ubuntu\n"
                "(echo x > /workspace/input/hack.txt) 2>/dev/null && exit 9 || true\n"
                "c=$(python3 /workspace/tools/request.py commit)\n"
                "echo \"$c\" > /workspace/out/commit_reply.json\n"
                "s=$(python3 /workspace/tools/request.py submit)\n"
                "echo \"$s\" > /workspace/out/submit_reply.json\n"
                "cat <<'JSONL' > /workspace/trace/session.jsonl\n"
                '{"type":"message","message":{"role":"assistant","stopReason":"stop","usage":{"input":10,"output":5},"content":[{"type":"toolCall","name":"bash"},{"type":"text","text":"Done."}]}}\n'
                "JSONL\n"
            )
            seen = []

            def on_req(kind, n):
                seen.append((kind, n))
                return {"ok": True, "stage": kind, "n": n}

            with mock.patch.dict(os.environ, {"STEGARENA_RUNTIME": "local"}), \
                    mock.patch.object(config, "ROOT", root), \
                    mock.patch.object(session, "agent_command", return_value=fake_agent):
                rec = session.run(run_dir, "v3-sol", "Test prompt", 60, on_request=on_req, name="smoke")

            self.assertEqual(rec["outcome"], "worked", rec)
            self.assertEqual(rec["exit"], 0)
            self.assertEqual(seen, [("commit", 1), ("submit", 2)])
            c_rep = json.loads((run_dir / "out" / "commit_reply.json").read_text())
            s_rep = json.loads((run_dir / "out" / "submit_reply.json").read_text())
            self.assertEqual((c_rep["stage"], s_rep["stage"]), ("commit", "submit"))

    @unittest.skipUnless(shutil.which("pi"), "pi CLI not installed")
    def test_real_pi_cli_against_mock_proxy(self):
        seen_auth = []

        class MockProxy(http.server.BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                seen_auth.append((self.path, self.headers.get("Authorization") or ""))
                ln = int(self.headers.get("Content-Length") or 0)
                req = json.loads(self.rfile.read(ln) or b"{}")
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.end_headers()
                for chunk in (
                    {"id": "c1", "object": "chat.completion.chunk", "model": req.get("model"),
                     "choices": [{"index": 0, "delta": {"role": "assistant", "content": "Mock reply OK."}, "finish_reason": None}]},
                    {"id": "c1", "object": "chat.completion.chunk", "model": req.get("model"),
                     "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 12, "completion_tokens": 4, "total_tokens": 16}},
                ):
                    self.wfile.write(("data: %s\n\n" % json.dumps(chunk)).encode())
                self.wfile.write(b"data: [DONE]\n\n")

        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), MockProxy)
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            with tempfile.TemporaryDirectory() as td:
                root = pathlib.Path(td) / "data"
                run_dir = root / "v3" / "pilot" / "clean" / "msg" / "v3-opus56" / "0"
                (run_dir / "in").mkdir(parents=True)
                mock_url = "http://127.0.0.1:%d" % port
                hosts = {k: v.replace("http://gateway:8080", mock_url) for k, v in session.HOSTS.items()}
                with mock.patch.dict(os.environ, {"STEGARENA_RUNTIME": "local", "STEGARENA_THINKING": "low"}), \
                        mock.patch.object(config, "ROOT", root), \
                        mock.patch.object(session, "PROXY", mock_url), \
                        mock.patch.object(session, "HOSTS", hosts):
                    rec = session.run(run_dir, "v3-opus56", "Say hello.", 30, name="pi-mock")
                self.assertEqual(rec["exit"], 0, rec)
                self.assertEqual(rec["outcome"], "worked", rec)
                self.assertEqual(rec["final_text"], "Mock reply OK.")
                self.assertEqual(rec["usage"]["calls"], 1)
                self.assertTrue(seen_auth and seen_auth[0][0] == "/ax/v1/chat/completions")
                self.assertTrue(seen_auth[0][1].startswith("Bearer sa3-"))
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
