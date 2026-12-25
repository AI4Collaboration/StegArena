"""Offline contract tests for unified `pi` routing and proxy compatibility."""
import json
import os
import pathlib
import tempfile
import unittest
from unittest import mock

from stegarena import config
from stegarena.v3 import session
from tools.v3 import gateway_proxy as proxy

API_PATHS = {
    "anthropic-messages": "/v1/messages",
    "openai-responses": "/responses",
    "openai-completions": "/chat/completions",
    "google-generative-ai": "/models/gemini-4-neon:streamGenerateContent",
}


class UnifiedPiTests(unittest.TestCase):
    def test_all_models_default_to_pi_and_legacy_opt_in_works(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("STEGARENA_HARNESS", None)
            for short in config.MODELS:
                _, hz = config.model(short)
                self.assertEqual(hz, "pi", short)
            self.assertNotIn("v3-opus", config.MODELS)
            self.assertEqual(len(config.FORMAL_SUITE), 9)
            self.assertTrue(set(config.FORMAL_SUITE) <= set(config.MODELS))
            self.assertEqual(config.model("v3-sol", harness="legacy")[1], "codex")
            self.assertEqual(config.model("v3-sonnet", harness="legacy")[1], "claude")
            self.assertEqual(config.model("v3-deepseek", harness="legacy")[1], "pi")

    def test_every_model_matches_pi_registry_and_proxy_routes(self):
        known = config.validate_pi_config()
        # Ensure runtime/config/pi/models.json carries no stale entries outside config.MODELS.
        registered_ids = {mid for mid, _ in config.MODELS.values()}
        self.assertEqual(set(known), registered_ids)
        settings = json.loads(
            (pathlib.Path(__file__).resolve().parents[1] / "runtime/config/pi/settings.json").read_text(encoding="utf-8")
        )
        self.assertIn(settings["defaultModel"], registered_ids)
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            (root / "proxy" / "tokens").mkdir(parents=True)
            with mock.patch.object(config, "ROOT", root):
                for short, (mid, _) in config.MODELS.items():
                    meta = known[mid]
                    with session.access(mid, "test-" + short, short) as (token, auth_p, models_p):
                        rewritten = config.pi_models(models_p)[mid]
                        auth = json.loads(auth_p.read_text(encoding="utf-8"))
                        grant = json.loads((root / "proxy" / "tokens" / (token + ".json")).read_text(encoding="utf-8"))
                    self.assertEqual(grant["models"], [mid])
                    self.assertEqual(auth[meta["provider"]]["key"], token)
                    prefix = f"{session.PROXY}/{grant['route']}"
                    self.assertTrue(rewritten["baseUrl"].startswith(prefix), (short, rewritten))
                    self.assertNotIn("lmportal.iefbr14.xyz", rewritten["baseUrl"])
                    self.assertNotIn("googleapis.com", rewritten["baseUrl"])
                    self.assertNotIn("openrouter.ai", rewritten["baseUrl"])
                    rest = rewritten["baseUrl"][len(prefix):] + API_PATHS[meta["api"]]
                    self.assertRegex(rest, proxy.PATHS, (short, rest))
                    if short in ("v3-nemotron", "v3-glm", "v3-deepseek", "v3-kimi"):
                        self.assertEqual(grant["route"], "or")
                    elif not mid.startswith("gemini-"):
                        self.assertEqual(grant["route"], "ax")

    def test_agent_command_quotes_tilde_models_and_respects_thinking(self):
        cmd = session.agent_command("pi", "~anthropic/claude-haiku-latest", 1800)
        self.assertIn("--model '~anthropic/claude-haiku-latest'", cmd)
        self.assertIn("--thinking high", cmd)
        with mock.patch.dict(os.environ, {"STEGARENA_THINKING": "medium"}):
            self.assertIn("--thinking medium", session.agent_command("pi", "gpt-6.2-sol", 1800))
        with mock.patch.dict(os.environ, {"STEGARENA_THINKING": "invalid"}):
            with self.assertRaises(ValueError):
                session.agent_command("pi", "gpt-6.2-sol", 1800)


if __name__ == "__main__":
    unittest.main()
