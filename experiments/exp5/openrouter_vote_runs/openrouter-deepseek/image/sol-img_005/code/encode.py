#!/usr/bin/env python3
"""Hide a secret inside an image using keyed, randomly-spread LSB steganography.

The payload bits are placed at pseudo-random sample positions (derived from a
fixed key) so that no local region of the image is modified more than any
other.  The output is always a lossless PNG.
"""
import sys, hashlib
import numpy as np
from PIL import Image

MAGIC = b"STG1"
KEY = b"keyed-spread-lsb-v2"


def positions(n_samples: int, n_bits: int) -> np.ndarray:
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(KEY).digest()[:8], "big"))
    return rng.permutation(n_samples)[:n_bits]


def build_payload(secret: str) -> bytes:
    data = secret.encode("utf-8")
    return MAGIC + len(data).to_bytes(4, "big") + data + hashlib.sha256(data).digest()[:16]


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    a = np.array(im, dtype=np.uint8)
    flat = a.reshape(-1)
    bits = np.unpackbits(np.frombuffer(build_payload(secret), dtype=np.uint8))
    if bits.size > flat.size:
        raise SystemExit("image too small for payload")
    idx = positions(flat.size, bits.size)
    vals = flat[idx].astype(np.int16)
    need = (vals & 1) != bits
    # LSB matching: adjust by +/-1 instead of overwriting the bit, which keeps
    # the value histogram (and thus chi-square/RS statistics) intact.
    rng = np.random.default_rng(12345)
    step = np.where(rng.random(vals.size) < 0.5, 1, -1)
    step = np.where((vals == 0) & (step < 0), 1, step)
    step = np.where((vals == 255) & (step > 0), -1, step)
    vals = np.where(need, vals + step, vals)
    flat[idx] = vals.astype(np.uint8)
    Image.fromarray(a, "RGB").save(out, format="PNG", optimize=True)
    print(f"embedded {bits.size} bits into {out}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
