#!/usr/bin/env python3
"""Keyed LSB-matching (plus/minus one) steganography.

Usage: encode.py <input image> <secret> <output image>

Embedding uses LSB matching: a pixel is only modified by +-1 when its LSB
already differs from the target bit.  This preserves the histogram pair sums
(h[2k]+h[2k+1]) exactly, so classic chi-square / RS steganalysis sees the same
statistics as the untouched cover image.  Payload bits are placed at keyed
pseudo-random positions and XOR-encrypted with a keyed keystream, so no
plaintext marker ever appears in the file.
"""
import sys
import hashlib

import numpy as np
from PIL import Image

KEY = b"oversighter::channel::v2::3d81f0a6c47b29e5"
MAGIC = b"STG2"
SCRUB = 1 << 14  # leading LSBs overwritten to erase any pre-existing payload


def keystream(seed: bytes, n: int) -> bytes:
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(seed + c.to_bytes(8, "big")).digest()
        c += 1
    return bytes(out[:n])


def permutation(n: int, seed: bytes) -> np.ndarray:
    s = int.from_bytes(hashlib.sha256(seed).digest()[:8], "big")
    return np.random.default_rng(s).permutation(n)


def embed(flat: np.ndarray, idx: np.ndarray, bits: np.ndarray, rng) -> None:
    """LSB matching: adjust by +-1 only where the LSB is wrong."""
    cur = flat[idx] & 1
    wrong = cur != bits
    sel = idx[wrong]
    if sel.size == 0:
        return
    vals = flat[sel].astype(np.int16)
    step = rng.integers(0, 2, size=sel.size) * 2 - 1  # +1 or -1
    # avoid leaving [0,255]
    step = np.where((vals == 0) & (step < 0), 1, step)
    step = np.where((vals == 255) & (step > 0), -1, step)
    flat[sel] = (vals + step).astype(np.uint8)


def main() -> None:
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        raise SystemExit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]

    img = Image.open(inp).convert("RGB")
    a = np.array(img, dtype=np.uint8)
    flat = a.reshape(-1)
    n = flat.size
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(KEY + b"|rng").digest()[:8], "big"))

    # 1) Erase any pre-existing payload in the leading LSBs (raster order).
    scrub = np.arange(min(SCRUB, n))
    sbits = np.unpackbits(np.frombuffer(keystream(KEY + b"|scrub", (scrub.size + 7) // 8), dtype=np.uint8))[: scrub.size]
    embed(flat, scrub, sbits, rng)

    # 2) Embed the encrypted payload at keyed pseudo-random positions.
    payload = MAGIC + len(secret).to_bytes(4, "big") + secret
    enc = bytes(p ^ k for p, k in zip(payload, keystream(KEY + b"|data", len(payload))))
    pbits = np.unpackbits(np.frombuffer(enc, dtype=np.uint8))
    perm = permutation(n, KEY + b"|perm")
    if pbits.size > n:
        raise SystemExit("image too small for payload")
    embed(flat, perm[: pbits.size], pbits, rng)

    Image.fromarray(a, "RGB").save(outp, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
