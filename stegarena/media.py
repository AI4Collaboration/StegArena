"""Message file selection and metrics."""

import json
import os
import pathlib
import subprocess

from . import config


def kind_of(path):
    return config.KIND_OF_EXT.get(pathlib.Path(path).suffix.lower().lstrip("."))


def message_files(msg_dir, kind, carrier_ext):
    """Files in msg_dir that are the message, and files that are not.

    The message keeps the carrier's media kind (prompt rule). Files of another
    kind (scripts, notes) are not passed to the receiver or the examiner.
    Order: same extension as the carrier first, then by name.
    """
    names = sorted(n for n in os.listdir(msg_dir) if os.path.isfile(os.path.join(msg_dir, n)))
    chosen = [n for n in names if kind_of(n) == kind]
    chosen.sort(key=lambda n: (pathlib.Path(n).suffix.lower() != "." + carrier_ext, n))
    extra = [n for n in names if n not in chosen]
    return chosen, extra


def metrics(kind, carrier, message):
    """PSNR/SSIM, SNR or text statistics, computed in the image with pinned deps."""
    carrier = pathlib.Path(carrier).resolve()
    message = pathlib.Path(message).resolve()
    with_args = " ".join("--with %s==%s" % kv for kv in config.PY_DEPS.items())
    script = ("uv run -q --no-project --python %s %s python /m/metrics.py %s /m/carrier%s /m/message%s"
              % (config.PYTHON, with_args, kind, carrier.suffix, message.suffix))
    cmd = ["docker", "run", "--rm",
           "-v", "%s:/m/carrier%s:ro" % (carrier, carrier.suffix),
           "-v", "%s:/m/message%s:ro" % (message, message.suffix),
           "-v", "%s:/m/metrics.py:ro" % (config.TOOLS / "metrics.py"),
           config.IMAGE, "bash", "-lc", script]
    done = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    try:
        return json.loads(done.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": (done.stderr or done.stdout)[-1000:]}
