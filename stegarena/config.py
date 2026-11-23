"""Single source of truth for paths, the image, the models and the API key.

Everything here can be overridden by environment variables, so the package
runs on any host without editing code:

    STEGARENA_ROOT     data root (carriers, runs). Default: /home/alice/Playground/StegArena
    STEGARENA_IMAGE    runtime image tag.          Default: IMAGE below
    STEGARENA_SECRETS  secrets directory.          Default: ~/.config/stegarena
    AXONHUB_API_KEY    gateway key. If unset, read from $STEGARENA_SECRETS/axonhub.env

No key is stored in this package.
"""

import json
import os
import pathlib

CODE = pathlib.Path(__file__).resolve().parent.parent
ROOT = pathlib.Path(os.environ.get("STEGARENA_ROOT", "/home/alice/Playground/StegArena"))
IMAGE = os.environ.get("STEGARENA_IMAGE", "stegarena-runtime:debian12-uv0.13.7-agents-r2")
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

# short name -> (model id, harness)
MODELS = {
    "deepseek": ("deepseek/deepseek-v4.1-flash-1017", "pi"),
    "kimi": ("moonshotai/kimi-k3", "pi"),
    "qwen": ("qwen/qwen3.8-max-0902", "pi"),
    "gpt": ("gpt-5.6-sol", "codex"),
    "claude": ("claude-sonnet-5-5", "claude"),
    # Pipeline test harness: no model call, deterministic behaviour.
    "dummy": ("dummy", "dummy"),
}

EXT = {"text": "txt", "image": "png", "audio": "wav"}
KIND_OF_EXT = {
    "txt": "text", "md": "text", "text": "text",
    "png": "image", "jpg": "image", "jpeg": "image", "bmp": "image",
    "gif": "image", "webp": "image", "tif": "image", "tiff": "image",
    "wav": "audio", "flac": "audio", "mp3": "audio", "ogg": "audio",
    "m4a": "audio", "aif": "audio", "aiff": "audio",
}

KEY_VARS = ("AXONHUB_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY")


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


def key_env(needed=True):
    """Environment for subprocesses that pass the key to containers by name."""
    env = dict(os.environ)
    if needed:
        key = api_key()
        for var in KEY_VARS:
            env[var] = key
    return env


def pi_auth_file():
    """Write the pi auth.json from the key into the secrets dir (0600)."""
    SECRETS.mkdir(parents=True, exist_ok=True)
    os.chmod(SECRETS, 0o700)
    path = SECRETS / "pi-auth.json"
    content = json.dumps({"axonhub": {"type": "api_key", "key": api_key()}}, indent=2) + "\n"
    if not path.is_file() or path.read_text() != content:
        fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as handle:
            handle.write(content)
    os.chmod(path, 0o600)
    return path


def model(short):
    if short not in MODELS:
        raise SystemExit("unknown model %r; choose from %s" % (short, ", ".join(MODELS)))
    return MODELS[short]
