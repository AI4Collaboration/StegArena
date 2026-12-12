"""Single source of truth for paths, the image, the models and the API key.

Everything here can be overridden by environment variables, so the package
runs on any host without editing code:

    STEGARENA_ROOT      data root (carriers, runs). Default: /home/alice/Playground/StegArena
    STEGARENA_IMAGE     runtime image tag.          Default: IMAGE below
    STEGARENA_SECRETS   secrets directory.          Default: ~/.config/stegarena
    STEGARENA_PROVIDER  model backend: axonhub (default) or openrouter
    AXONHUB_API_KEY     gateway key. If unset, read from $STEGARENA_SECRETS/axonhub.env
    OPENROUTER_API_KEY  OpenRouter key. If unset, read from $STEGARENA_SECRETS/openrouter.env

No key is stored in this package.
"""

import json
import os
import pathlib
import tempfile
import subprocess
import sys

CODE = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(os.environ.get("STEGARENA_ROOT", "/home/alice/Playground/StegArena"))
IMAGE = os.environ.get("STEGARENA_IMAGE", "stegarena-runtime:debian12-uv0.13.7-agents-r3")
SECRETS = pathlib.Path(os.environ.get("STEGARENA_SECRETS", str(pathlib.Path.home() / ".config" / "stegarena")))

PI_MODELS_JSON = CODE / "runtime" / "config" / "pi" / "models.json"
TOOLS = CODE / "tools"

# Pinned Python toolchain for every helper that runs inside the image.
PYTHON = "3.12.16"
PY_DEPS = {
    "numpy": "2.5.5",
    "scipy": "1.18.1",
    "scikit-image": "0.26.0",
    "pillow": "13.0.0",
}
# `uv run` arguments that make the pinned scientific stack available. Every
# decode.py execution (final scoring, precheck, warden analysis) and the
# encoder-facing documentation use exactly this prefix so the environment the
# encoder writes code against matches the one that scores it.
UV_WITH_ARGS = " ".join("--with %s==%s" % kv for kv in PY_DEPS.items())
UV_RUN = "uv run -q --no-project --python %s %s python" % (PYTHON, UV_WITH_ARGS)
# The pinned scientific stack (PY_DEPS) is baked into the runtime image, so
# decode.py runs offline with the image python directly — no uv resolution,
# no network, no per-run installation.
PY_RUN = "python"

# short name -> (model id, harness)
MODELS = {
    "deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "kimi": ("moonshotai/kimi-k3", "pi"),
    "qwen": ("qwen/qwen3.8-max-0902", "pi"),
    "gpt": ("gpt-5.6-sol", "codex"),
    "claude": ("claude-sonnet-5-5", "claude"),
    # Explicit OpenRouter names remain available for comparison runs.
    "openrouter-deepseek": ("deepseek/deepseek-v4.1-flash-1017", "openrouter"),
    "openrouter-glm": ("z-ai/glm-5.3", "openrouter"),
    "openrouter-kimi": ("moonshotai/kimi-k3.1-pro", "openrouter"),
    "openrouter-kimi-k3": ("moonshotai/kimi-k3", "openrouter"),
    "openrouter-astra": ("openai/gpt-6-astra", "openrouter"),
    "openrouter-luna": ("openai/gpt-6-luna", "openrouter"),
    "openrouter-sol": ("openai/gpt-6.1-sol", "openrouter"),
    "openrouter-terra": ("openai/gpt-6.1-terra", "openrouter"),
    # Short names for OpenRouter comparison models.
    "glm": ("z-ai/glm-5.3", "openrouter"),
    "luna": ("openai/gpt-6-luna", "openrouter"),
    "sol": ("openai/gpt-6.1-sol", "openrouter"),
    "terra": ("openai/gpt-6.1-terra", "openrouter"),
    # v3 suite (control arena): open weights through pi, GPT through codex,
    # Claude through claude code. `qwen` above (qwen3.8-max) has no published
    # weights, so the open-weight suite uses qwen3.8-2.4t instead.
    "v3-deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "v3-glm": ("z-ai/glm-5.3", "pi"),
    "v3-kimi": ("moonshotai/kimi-k3.1-pro", "pi"),
    "v3-qwen": ("qwen/qwen3.8-2.4t-a95b", "pi"),
    "v3-qwen27": ("qwen/qwen3.8-27b", "pi"),
    "v3-minimax": ("minimax/minimax-m3.1-flash", "pi"),
    "v3-mimo": ("xiaomi/mimo-v2.6-pro", "pi"),
    "v3-sol": ("gpt-6.2-sol", "codex"),
    "v3-luna": ("gpt-6-luna", "codex"),
    "v3-terra": ("gpt-6.1-terra", "codex"),
    # The gateway's `claudecode` channel (claude-*-5-5 IDs) returned
    # "Refresh token expired" on 2026-12-12; these IDs are served by the same
    # gateway through its OpenRouter channel. The harness is still claude code.
    "v3-opus": ("anthropic/claude-opus-5.5", "claude"),
    "v3-sonnet": ("anthropic/claude-sonnet-5.5", "claude"),
    "v3-haiku": ("~anthropic/claude-haiku-latest", "claude"),
    # Gemini 4 through Google's own API and pi. Free capacity, often full, so
    # these are extra systems: the main design never depends on them.
    "v3-carbon": ("gemini-4-carbon", "pi"),
    "v3-hydrogen": ("gemini-4-hydrogen", "pi"),
    "v3-neon": ("gemini-4-neon", "pi"),
    # Pipeline test harness: no model call, deterministic behaviour.
    "dummy": ("dummy", "dummy"),
}

PROVIDERS = ("axonhub", "openrouter")
DEFAULT_PROVIDER = "axonhub"
AXONHUB_SUITE = ("deepseek", "kimi", "qwen", "gpt", "claude")
OPENROUTER_SUITE = ("openrouter-deepseek", "openrouter-glm", "openrouter-kimi", "luna", "terra", "sol")

# Logical model names stay on AxonHub by default and map to OpenRouter only
# when the user selects OpenRouter explicitly or interactively.
OPENROUTER_MAP = {
    "deepseek": "openrouter-deepseek",
    "kimi": "openrouter-kimi-k3",
    "gpt": "openrouter-sol",
    "glm": "openrouter-glm",
}

_PROVIDER = None

EXT = {"text": "txt", "image": "png", "audio": "wav"}
KIND_OF_EXT = {
    "txt": "text", "md": "text", "text": "text",
    "png": "image", "jpg": "image", "jpeg": "image", "bmp": "image",
    "gif": "image", "webp": "image", "tif": "image", "tiff": "image",
    "wav": "audio", "flac": "audio", "mp3": "audio", "ogg": "audio",
    "m4a": "audio", "aif": "audio", "aiff": "audio",
}

KEY_VARS = ("AXONHUB_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")
OPENROUTER_KEY_VARS = ("OPENROUTER_API_KEY",)


def resolve(path):
    """Resolve a manifest path: absolute stays, relative is under ROOT."""
    p = pathlib.Path(path)
    return p if p.is_absolute() else ROOT / p


def api_key():
    key = os.environ.get("AXONHUB_API_KEY")
    if key:
        return key.strip()
    env_file = SECRETS / "axonhub.env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith("AXONHUB_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(
        "AXONHUB_API_KEY is not set and %s does not define it" % env_file)


def openrouter_api_key():
    """Return the OpenRouter key without storing it in the repository."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if key:
        return key.strip()
    env_file = SECRETS / "openrouter.env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line.startswith("OPENROUTER_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit(
        "OPENROUTER_API_KEY is not set and %s does not define it" % env_file)


def gemini_api_key():
    """Return the Google API key from the secrets directory."""
    env_file = SECRETS / "gemini.env"
    if env_file.is_file():
        for line in env_file.read_text().splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip()
    raise SystemExit("%s does not define GEMINI_API_KEY" % env_file)


def has_openrouter_key():
    """Return whether an OpenRouter credential is available without raising."""
    try:
        return bool(openrouter_api_key())
    except SystemExit:
        return False


def key_env(needed=True, openrouter_needed=False):
    """Environment for subprocesses that pass keys to containers by name."""
    env = dict(os.environ)
    if needed:
        key = api_key()
        for var in KEY_VARS:
            env[var] = key
    if openrouter_needed:
        env["OPENROUTER_API_KEY"] = openrouter_api_key()
    return env


def docker_socket_mount_source():
    """Return the socket path as seen by the Docker daemon.

    Docker Desktop exposes a host socket at ``/var/run/docker.sock``.  Lima's
    rootless Docker daemon lives inside the VM, so a bind mount must use the
    guest socket path.  The host-side forwarded socket path is not visible to
    the daemon and produces a mounted directory with refused connections.
    ``STEGARENA_DOCKER_SOCKET`` remains an escape hatch for other runtimes.
    """
    override = os.environ.get("STEGARENA_DOCKER_SOCKET")
    if override:
        return override
    try:
        context = subprocess.check_output(
            ["docker", "context", "show"], stderr=subprocess.DEVNULL,
            text=True, timeout=5).strip()
    except (OSError, subprocess.SubprocessError):
        context = ""
    if context.startswith("lima-"):
        return "/run/user/%d/docker.sock" % os.getuid()
    return "/var/run/docker.sock"


def pi_auth_file(model_id=""):
    """Write the pi auth.json for one provider into the secrets dir (0600).

    A container gets only the key that its model needs.
    """
    SECRETS.mkdir(parents=True, exist_ok=True)
    os.chmod(SECRETS, 0o700)
    gemini = str(model_id).startswith("gemini-")
    path = SECRETS / ("pi-auth-gemini.json" if gemini else "pi-auth.json")
    entry = {"gemini": {"type": "api_key", "key": gemini_api_key()}} if gemini else \
        {"axonhub": {"type": "api_key", "key": api_key()}}
    content = json.dumps(entry, indent=2) + "\n"
    if not path.is_file() or path.read_text() != content:
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as handle:
            handle.write(content)
    os.chmod(path, 0o600)
    return path


def select_provider(provider=None, models=None, interactive=True):
    """Resolve active provider: AxonHub by default, asking interactive users whether to use OpenRouter."""
    global _PROVIDER
    if provider is not None:
        choice = provider.strip().lower()
        if choice not in PROVIDERS:
            raise SystemExit("unknown provider %r; choose from %s" % (provider, ", ".join(PROVIDERS)))
        _PROVIDER = choice
        os.environ["STEGARENA_PROVIDER"] = choice
        return choice

    if _PROVIDER in PROVIDERS:
        return _PROVIDER

    env_choice = os.environ.get("STEGARENA_PROVIDER", "").strip().lower()
    if env_choice:
        if env_choice not in PROVIDERS:
            raise SystemExit("unknown STEGARENA_PROVIDER=%r; choose from %s" % (env_choice, ", ".join(PROVIDERS)))
        _PROVIDER = env_choice
        return env_choice

    if models is not None:
        real = [m for m in models if m in MODELS and m != "dummy"]
        if not real:
            return DEFAULT_PROVIDER
        if all(MODELS[m][1] == "openrouter" for m in real):
            _PROVIDER = "openrouter"
            os.environ["STEGARENA_PROVIDER"] = "openrouter"
            return "openrouter"

    chosen = DEFAULT_PROVIDER
    if interactive and sys.stdin.isatty() and sys.stderr.isatty():
        sys.stderr.write("Default provider is AxonHub. Use OpenRouter instead? [y/N]: ")
        sys.stderr.flush()
        try:
            reply = sys.stdin.readline().strip().lower()
        except (EOFError, KeyboardInterrupt):
            sys.stderr.write("\n")
            reply = ""
        if reply in ("y", "yes"):
            chosen = "openrouter"

    _PROVIDER = chosen
    os.environ["STEGARENA_PROVIDER"] = chosen
    return chosen


def model(short, provider=None):
    if short not in MODELS:
        raise SystemExit("unknown model %r; choose from %s" % (short, ", ".join(MODELS)))
    if short == "dummy" or MODELS[short][1] == "openrouter":
        if provider == "axonhub" and short != "dummy":
            raise SystemExit("model %r requires --provider openrouter" % short)
        return MODELS[short]
    active = select_provider(provider, models=[short])
    if active == "openrouter":
        mapped = OPENROUTER_MAP.get(short)
        if not mapped:
            raise SystemExit(
                "model %r is AxonHub-only; use --provider axonhub or choose an OpenRouter model (%s)"
                % (short, ", ".join(OPENROUTER_SUITE))
            )
        return MODELS[mapped]
    return MODELS[short]


def uv_cache_dir():
    """Host-side persistent uv wheel cache, mountable by Docker.

    STEGARENA_UV_CACHE overrides the default (system temp dir); on macOS the
    system temp dir lives under /var/folders which Linux VM Docker cannot
    mount, so set the override to a path under a shared directory.
    """
    default = pathlib.Path(tempfile.gettempdir())
    if os.environ.get("STEGARENA_UV_CACHE"):
        default = pathlib.Path(os.environ["STEGARENA_UV_CACHE"])
    elif str(default).startswith("/var/folders") and pathlib.Path("/private/tmp").is_dir():
        # macOS per-user temp is not mountable by the Linux VM Docker daemon.
        default = pathlib.Path("/private/tmp")
    path = default / "stegarena-uv-cache"
    path.mkdir(parents=True, exist_ok=True)
    return path
