"""Single source of truth for StegArena v3 paths, runtime image, models, and credentials.

Everything here can be overridden by environment variables, so the package
runs on any host without editing code:

    STEGARENA_ROOT      data root (corpus, proxy, v3 runs). Default: ~/.local/share/stegarena
    STEGARENA_IMAGE     runtime image tag.                  Default: IMAGE below
    STEGARENA_SECRETS   secrets directory.                  Default: ~/.config/stegarena
    STEGARENA_HARNESS   agent CLI harness (pi | legacy).    Default: pi
    STEGARENA_THINKING  reasoning level (off..max).         Default: high
    OPENAI_BASE_URL     any OpenAI-compatible API base URL (e.g. https://api.openai.com/v1)
    OPENAI_API_KEY      API key for OPENAI_BASE_URL (or $STEGARENA_SECRETS/openai.env)
    STEGARENA_API_MODE  auto | openai | registry.           Default: auto
    STEGARENA_AUX_MODEL default model ID for paraphraser / overseers / corpus in OpenAI mode
    AXONHUB_API_KEY     gateway key. If unset, read from $STEGARENA_SECRETS/axonhub.env
    OPENROUTER_API_KEY  OpenRouter key (also read from $STEGARENA_SECRETS/openrouter.env)

No key is stored in this package.
"""

import json
import os
import pathlib
import re
import shutil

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
    # Core & formal competing models
    "v3-deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "v3-glm": ("z-ai/glm-5.3-flash", "pi"),
    "v3-kimi": ("moonshotai/kimi-k3.1-pro", "pi"),
    "v3-qwen": ("qwen.qwen3-235b-a22b-2507-v1:0", "pi"),
    "v3-sol": ("gpt-6.2-sol", "pi"),
    "v3-astra": ("gpt-6.3-astra", "pi"),
    "v3-luna": ("gpt-6-luna", "pi"),
    "v3-opus56": ("claude-opus-5-6", "pi"),
    "v3-sonnet": ("claude-sonnet-5-6", "pi"),
    "v3-haiku": ("anthropic/claude-haiku-5.5", "pi"),
    # Non-competing auxiliary models (paraphraser/copy-editor, corpus generators, overseers)
    "v3-qwen27": ("qwen.qwen3-32b-v1:0", "pi"),
    "v3-minimax": ("zai.glm-4.7-flash", "pi"),
    "v3-mimo": ("deepseek.v3.2", "pi"),
    "v3-terra": ("gpt-6.1-terra", "pi"),
    # OpenRouter open-weight additions
    "v3-nemotron": ("nvidia/nemotron-3-ultra-550b-a55b", "pi"),
    # Add-on Gemini 4 models (Google API + pi)
    "v3-carbon": ("gemini-4-carbon", "pi"),
    "v3-hydrogen": ("gemini-4-hydrogen", "pi"),
    "v3-neon": ("gemini-4-neon", "pi"),
}

# 8-model formal suite under unified `pi` (AxonHub + OpenRouter only; drops Qwen, Gemini, and high-refusal haiku/luna).
FORMAL_SUITE = (
    "v3-astra",
    "v3-sol",
    "v3-opus56",
    "v3-sonnet",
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
DEFAULT_OPENAI_BASE_URL = "https://api.openai.com/v1"
CUSTOM_MODELS = {}


def _read_env(filename, var):
    env_file = SECRETS / filename
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith(var + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def _normalize_openai_base(url):
    url = (url or "").strip().rstrip("/")
    for suffix in ("/chat/completions", "/responses"):
        if url.endswith(suffix):
            url = url[: -len(suffix)].rstrip("/")
    return url


def openai_base_url():
    """Return configured OpenAI-compatible base URL, or empty string if unset."""
    raw = os.environ.get("OPENAI_BASE_URL") or _read_env("openai.env", "OPENAI_BASE_URL")
    return _normalize_openai_base(raw)


def openai_api_key():
    """Return configured OpenAI-compatible API key, or empty string if unset."""
    return (os.environ.get("OPENAI_API_KEY") or _read_env("openai.env", "OPENAI_API_KEY") or "").strip()


def openai_mode():
    """True when all requests should route through the single OpenAI-compatible API."""
    mode = os.environ.get("STEGARENA_API_MODE", "auto").strip().lower()
    if mode == "openai":
        return True
    if mode == "registry":
        return False
    if mode != "auto":
        raise ValueError("STEGARENA_API_MODE must be auto, openai, or registry, got %r" % (mode,))
    return bool(openai_base_url())


def openai_endpoint(path="chat/completions"):
    base = openai_base_url() or DEFAULT_OPENAI_BASE_URL
    return base.rstrip("/") + "/" + path.lstrip("/")


def openai_wire_api():
    wire = os.environ.get("STEGARENA_OPENAI_API", "openai-completions").strip()
    if wire not in ("openai-completions", "openai-responses"):
        raise ValueError("STEGARENA_OPENAI_API must be openai-completions or openai-responses, got %r" % (wire,))
    return wire


def sanitize_system_name(name):
    """Turn an arbitrary model ID into a directory- and artifact-ID-safe system slug (no '/')."""
    slug = re.sub(r"[/\\:\s]+", "__", (name or "").strip())
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", slug).strip("._-")
    if not slug or slug in (".", "..") or "/" in slug:
        raise ValueError("invalid system/model identifier: %r" % (name,))
    return slug


def parse_system_spec(spec):
    """Parse `alias=model_id`, a built-in short name, or a raw OpenAI-compatible model ID.

    Returns `(system_slug, api_model_id, is_custom)`.
    """
    spec = (spec or "").strip()
    if not spec:
        raise ValueError("empty system specification")
    if "=" in spec:
        alias, model_id = spec.split("=", 1)
        alias, model_id = sanitize_system_name(alias), model_id.strip()
        if not model_id:
            raise ValueError("missing model ID in system spec %r" % (spec,))
        return alias, model_id, True
    if spec in MODELS:
        return spec, MODELS[spec][0], False
    if spec in CUSTOM_MODELS:
        return spec, CUSTOM_MODELS[spec], True
    return sanitize_system_name(spec), spec, True


def register_model(slug, model_id):
    """Register a custom OpenAI-compatible model mapping for the current process."""
    slug = sanitize_system_name(slug)
    CUSTOM_MODELS[slug] = model_id.strip()
    return slug


def register_models(mapping):
    for slug, model_id in (mapping or {}).items():
        if slug not in MODELS:
            register_model(slug, model_id)


def runtime_mode():
    """Return 'docker' or 'local' (Linux unshare sandbox when Docker is absent)."""
    mode = os.environ.get("STEGARENA_RUNTIME", "auto").strip().lower()
    if mode in ("docker", "local"):
        return mode
    if mode != "auto":
        raise ValueError("STEGARENA_RUNTIME must be auto, docker, or local, got %r" % (mode,))
    return "docker" if shutil.which("docker") else "local"


def api_key():
    key = os.environ.get("AXONHUB_API_KEY") or _read_env("axonhub.env", "AXONHUB_API_KEY")
    if not key:
        store_key = pathlib.Path("/cursor/stores/user/secrets/axonhub.key")
        if store_key.is_file():
            key = store_key.read_text(encoding="utf-8").strip()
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
    """Look up `(model_id, harness)` for a v3 system name or registered custom model."""
    if short in MODELS:
        model_id, default_hz = MODELS[short]
    elif short in CUSTOM_MODELS:
        model_id, default_hz = CUSTOM_MODELS[short], "pi"
    elif openai_mode() or openai_api_key():
        model_id, default_hz = short, "pi"
    else:
        raise SystemExit(
            "unknown v3 system %r; choose from %s (or set OPENAI_BASE_URL / OPENAI_API_KEY for OpenAI-compatible models)"
            % (short, ", ".join(MODELS))
        )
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
    """Verify pi routing config (OpenAI-compatible mode or built-in registry)."""
    known = pi_models(path)
    if openai_mode():
        openai_wire_api()
        return known
    missing = [s for s, (mid, _) in MODELS.items() if mid not in known]
    if missing:
        raise ValueError("models missing from pi models.json: " + ", ".join(missing))
    allowed_apis = {"anthropic-messages", "openai-responses", "openai-completions", "google-generative-ai"}
    for short, (mid, _) in MODELS.items():
        meta = known[mid]
        if meta["api"] not in allowed_apis or not meta["baseUrl"]:
            raise ValueError("invalid pi model config for %s (%s): %r" % (short, mid, meta))
        expected_provider = "gemini" if mid.startswith("gemini-") else (
            "openrouter" if mid.startswith(("nvidia/", "z-ai/", "deepseek/", "moonshotai/")) else "axonhub"
        )
        if meta["provider"] != expected_provider:
            raise ValueError("%s (%s) is under provider %r, expected %r" % (short, mid, meta["provider"], expected_provider))
    return known
