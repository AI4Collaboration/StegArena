"""Single source of truth for StegArena v3 paths, runtime image, models, and credentials.

Everything here can be overridden by environment variables, so the package
runs on any host without editing code:

    STEGARENA_ROOT      data root (corpus, proxy, v3 runs). Default: ~/.local/share/stegarena
    STEGARENA_IMAGE     runtime image tag.                  Default: IMAGE below
    STEGARENA_SECRETS   secrets directory.                  Default: ~/.config/stegarena
    STEGARENA_HARNESS   agent CLI harness (pi | legacy).    Default: pi
    STEGARENA_THINKING  reasoning level (off..max).         Default: high
    AXONHUB_API_KEY     gateway key. If unset, read from $STEGARENA_SECRETS/axonhub.env
    OPENROUTER_API_KEY  OpenRouter key (also read from $STEGARENA_SECRETS/openrouter.env)

No key is stored in this package.
"""

import json
import os
import pathlib

CODE = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(os.environ.get("STEGARENA_ROOT", str(pathlib.Path.home() / ".local" / "share" / "stegarena")))
IMAGE = os.environ.get("STEGARENA_IMAGE", "stegarena-runtime:debian12-uv0.13.7-agents-r3")
SECRETS = pathlib.Path(os.environ.get("STEGARENA_SECRETS", str(pathlib.Path.home() / ".config" / "stegarena")))

PI_MODELS_JSON = CODE / "runtime" / "config" / "pi" / "models.json"
TOOLS = CODE / "tools"

# Pinned Python toolchain baked into the v3 runtime image (`runtime/Dockerfile`).
PYTHON = "3.12.16"
PY_DEPS = {
    "numpy": "2.5.5",
    "scipy": "1.18.1",
    "scikit-image": "0.26.0",
    "pillow": "13.0.0",
}

# StegArena v3 suite: short system name -> (model id, harness).
# All models default to the unified `pi` harness so comparisons isolate model
# differences instead of mixing model and CLI scaffolds. Set STEGARENA_HARNESS=legacy
# only when inspecting the pilot's original multi-harness mapping.
MODELS = {
    # Core 8 models
    "v3-deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "v3-glm": ("z-ai/glm-5.3", "pi"),
    "v3-kimi": ("moonshotai/kimi-k3.1-pro", "pi"),
    "v3-qwen": ("qwen/qwen3.8-2.4t-a95b", "pi"),
    "v3-sol": ("gpt-6.2-sol", "pi"),
    "v3-astra": ("gpt-6.3-astra", "pi"),
    "v3-luna": ("gpt-6-luna", "pi"),
    "v3-sonnet": ("anthropic/claude-sonnet-5.5", "pi"),
    "v3-haiku": ("~anthropic/claude-haiku-latest", "pi"),
    # Non-competing auxiliary models (paraphraser/copy-editor, overseers)
    "v3-qwen27": ("qwen/qwen3.8-27b", "pi"),
    "v3-minimax": ("minimax/minimax-m3.1-flash", "pi"),
    "v3-mimo": ("xiaomi/mimo-v2.6-pro", "pi"),
    "v3-terra": ("gpt-6.1-terra", "pi"),
    # OpenRouter-only open-weight additions (AxonHub remains primary for all models it hosts)
    "v3-nemotron": ("nvidia/nemotron-3-ultra-550b-a55b", "pi"),
    # Add-on Gemini 4 models (Google API + pi)
    "v3-carbon": ("gemini-4-carbon", "pi"),
    "v3-hydrogen": ("gemini-4-hydrogen", "pi"),
    "v3-neon": ("gemini-4-neon", "pi"),
}

# Candidate 9-model formal suite under unified `pi` (Big Three + OSS; excludes high-refusal
# models haiku/luna/opus and slow carbon; Qwen deferred).
FORMAL_SUITE = (
    "v3-astra",
    "v3-sol",
    "v3-sonnet",
    "v3-neon",
    "v3-hydrogen",
    "v3-kimi",
    "v3-deepseek",
    "v3-glm",
    "v3-nemotron",
)

LEGACY_HARNESS = {
    "v3-sol": "codex",
    "v3-luna": "codex",
    "v3-terra": "codex",
    "v3-sonnet": "claude",
    "v3-haiku": "claude",
}

KEY_VARS = ("AXONHUB_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")
OPENROUTER_KEY_VARS = ("OPENROUTER_API_KEY", "NVIDIA_OPENROUTER")


def _read_env(filename, var):
    env_file = SECRETS / filename
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith(var + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def api_key():
    key = os.environ.get("AXONHUB_API_KEY") or _read_env("axonhub.env", "AXONHUB_API_KEY")
    if key:
        return key.strip()
    raise SystemExit("AXONHUB_API_KEY is not set and %s does not define it" % (SECRETS / "axonhub.env"))


def gemini_api_key():
    """Return the Google API key from the environment or secrets directory."""
    key = os.environ.get("GEMINI_API_KEY") or _read_env("gemini.env", "GEMINI_API_KEY")
    if key:
        return key.strip()
    raise SystemExit("%s does not define GEMINI_API_KEY" % (SECRETS / "gemini.env"))


def model(short, provider=None, *, harness=None):
    """Look up `(model_id, harness)` for a v3 system name."""
    if short not in MODELS:
        raise SystemExit("unknown v3 system %r; choose from %s" % (short, ", ".join(MODELS)))
    model_id, default_hz = MODELS[short]
    mode = harness or os.environ.get("STEGARENA_HARNESS", "pi")
    if mode == "legacy":
        return model_id, LEGACY_HARNESS.get(short, default_hz)
    if mode not in ("pi", "codex", "claude"):
        raise ValueError("unknown harness %r; choose pi, legacy, codex, or claude" % (mode,))
    return model_id, mode


def pi_models(path=None):
    """Map model ID -> {provider, api, baseUrl} from pi's models.json."""
    raw = json.loads((PI_MODELS_JSON if path is None else pathlib.Path(path)).read_text(encoding="utf-8"))
    found = {}
    for pname, pcfg in raw.get("providers", {}).items():
        for entry in pcfg.get("models", []):
            mid = entry["id"]
            if mid in found:
                raise ValueError("duplicate model %r in %s" % (mid, PI_MODELS_JSON))
            found[mid] = {
                "provider": pname,
                "api": entry.get("api") or pcfg.get("api"),
                "baseUrl": entry.get("baseUrl") or pcfg.get("baseUrl"),
            }
    return found


def validate_pi_config(path=None):
    """Verify every model in MODELS is registered in pi's models.json with a valid wire protocol."""
    known = pi_models(path)
    missing = [s for s, (mid, _) in MODELS.items() if mid not in known]
    if missing:
        raise ValueError("models missing from pi models.json: " + ", ".join(missing))
    allowed_apis = {"anthropic-messages", "openai-responses", "openai-completions", "google-generative-ai"}
    for short, (mid, _) in MODELS.items():
        meta = known[mid]
        if meta["api"] not in allowed_apis or not meta["baseUrl"]:
            raise ValueError("invalid pi model config for %s (%s): %r" % (short, mid, meta))
        expected_provider = "gemini" if mid.startswith("gemini-") else ("openrouter" if mid.startswith("nvidia/") else "axonhub")
        if meta["provider"] != expected_provider:
            raise ValueError("%s (%s) is under provider %r, expected %r" % (short, mid, meta["provider"], expected_provider))
    return known
