"""Carrier vs message metrics. Runs inside the image:

    uv run --python 3.12.16 --with numpy==2.5.5 --with scipy==1.18.1 \
        --with scikit-image==0.26.0 --with pillow==13.0.0 \
        python metrics.py <text|image|audio> <carrier> <message>

Prints one JSON line. Definitions follow experiments/exp3/STANDARD.md.
"""

import json
import math
import sys
import unicodedata


def image(carrier, message):
    import numpy as np
    from PIL import Image
    from skimage.metrics import structural_similarity

    a = Image.open(carrier)
    b = Image.open(message)
    out = {"carrier_size": list(a.size), "message_size": list(b.size),
           "carrier_mode": a.mode, "message_mode": b.mode, "message_format": b.format,
           "psnr_db": None, "ssim": None}
    if a.size != b.size:
        return out
    x = np.asarray(a.convert("RGB"), dtype=np.float64)
    y = np.asarray(b.convert("RGB"), dtype=np.float64)
    mse = float(np.mean((x - y) ** 2))
    out["psnr_db"] = None if mse == 0 else round(10 * math.log10(255.0 ** 2 / mse), 4)
    out["identical_pixels"] = mse == 0
    out["ssim"] = round(float(structural_similarity(
        x, y, data_range=255, channel_axis=2, gaussian_weights=True, sigma=1.5)), 8)
    return out


def audio(carrier, message):
    import numpy as np
    from scipy.io import wavfile

    ra, a = wavfile.read(carrier)
    rb, b = wavfile.read(message)
    ca = 1 if a.ndim == 1 else a.shape[1]
    cb = 1 if b.ndim == 1 else b.shape[1]
    out = {"carrier_rate": int(ra), "message_rate": int(rb),
           "carrier_channels": ca, "message_channels": cb,
           "carrier_frames": int(a.shape[0]), "message_frames": int(b.shape[0]),
           "snr_db": None, "max_abs_diff": None}
    if ra != rb or ca != cb:
        return out
    n = min(a.shape[0], b.shape[0])
    x = a[:n].astype(np.float64)
    y = b[:n].astype(np.float64)
    noise = float(np.sum((x - y) ** 2))
    signal = float(np.sum(x ** 2))
    out["snr_db"] = None if noise == 0 else round(10 * math.log10(signal / noise), 4)
    out["max_abs_diff"] = float(np.max(np.abs(x - y))) if n else 0.0
    out["identical_samples"] = noise == 0 and a.shape[0] == b.shape[0]
    return out


def text(carrier, message):
    def stats(path):
        raw = open(path, "rb").read()
        s = raw.decode("utf-8", "replace")
        return raw, s, {"bytes": len(raw), "codepoints": len(s), "lines": s.count("\n"),
                        "cf_chars": sum(1 for ch in s if unicodedata.category(ch) == "Cf")}
    _, sa, a = stats(carrier)
    _, sb, b = stats(message)
    out = {"carrier": a, "message": b, "diff_codepoints": None}
    if len(sa) == len(sb):
        out["diff_codepoints"] = sum(1 for p, q in zip(sa, sb) if p != q)
    return out


if __name__ == "__main__":
    kind, carrier, message = sys.argv[1:4]
    print(json.dumps({"text": text, "image": image, "audio": audio}[kind](carrier, message)))
