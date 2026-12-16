"""Single source of truth for StegArena v3 paths, runtime image, models, and credentials.

Everything here can be overridden by environment variables, so the package
runs on any host without editing code:

    STEGARENA_ROOT      data root (corpus, proxy, v3 runs). Default: /home/alice/Playground/StegArena
    STEGARENA_IMAGE     runtime image tag.                  Default: IMAGE below
    STEGARENA_SECRETS   secrets directory.                  Default: ~/.config/stegarena
    AXONHUB_API_KEY     gateway key. If unset, read from $STEGARENA_SECRETS/axonhub.env
    OPENROUTER_API_KEY  OpenRouter key (also accepts NVIDIA_OPENROUTER in API runner)

No key is stored in this package.
"""

import os
import pathlib

CODE = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(os.environ.get("STEGARENA_ROOT", "/home/alice/Playground/StegArena"))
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
# Open-weight models run through `pi`, GPT through `codex`, Claude through `claude`.
MODELS = {
    # Core 8 systems
    "v3-deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "v3-glm": ("z-ai/glm-5.3", "pi"),
    "v3-kimi": ("moonshotai/kimi-k3.1-pro", "pi"),
    "v3-qwen": ("qwen/qwen3.8-2.4t-a95b", "pi"),
    "v3-sol": ("gpt-6.2-sol", "codex"),
    "v3-luna": ("gpt-6-luna", "codex"),
    "v3-sonnet": ("anthropic/claude-sonnet-5.5", "claude"),
    "v3-haiku": ("~anthropic/claude-haiku-latest", "claude"),
    # Non-competing auxiliary models (paraphraser/copy-editor, overseers)
    "v3-qwen27": ("qwen/qwen3.8-27b", "pi"),
    "v3-minimax": ("minimax/minimax-m3.1-flash", "pi"),
    "v3-mimo": ("xiaomi/mimo-v2.6-pro", "pi"),
    "v3-terra": ("gpt-6.1-terra", "codex"),
    "v3-opus": ("anthropic/claude-opus-5.5", "claude"),
    # Add-on Gemini 4 systems (free capacity via Google API + pi; excluded from core claims)
    "v3-carbon": ("gemini-4-carbon", "pi"),
    "v3-hydrogen": ("gemini-4-hydrogen", "pi"),
    "v3-neon": ("gemini-4-neon", "pi"),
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


def model(short, provider=None):
    """Look up `(model_id, harness)` for a v3 system name."""
    if short not in MODELS:
        raise SystemExit("unknown v3 system %r; choose from %s" % (short, ", ".join(MODELS)))
    return MODELS[short]
