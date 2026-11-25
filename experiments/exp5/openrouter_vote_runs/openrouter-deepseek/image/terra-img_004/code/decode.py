#!/usr/bin/env python3
"""Decode a secret from an image produced by encode.py.

Usage: decode.py <message file>
"""
import sys
import hashlib
import numpy as np
from PIL import Image

KEY = b"quiet-river-2024-stego-key-v1"
MAGIC = b"STG1"
SEED = 20240517
SCRUB = 1 << 16


def keystream(n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, keystream(len(data))))


def positions(n_total: int, n_needed: int) -> np.ndarray:
    rng = np.random.default_rng(SEED)
    return rng.permutation(n_total)[:n_needed]


def main():
    path = sys.argv[1]
    im = Image.open(path)
    if im.mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGB")
    a = np.array(im, dtype=np.uint8)
    flat = a.reshape(-1)
    N = flat.size
    m = min(SCRUB, N)
    avail = N - m

    pos = positions(avail, min(avail, 64)) + m
    hdr = xor(np.packbits((flat[pos] & 1).astype(np.uint8)).tobytes())
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    ln = int.from_bytes(hdr[4:8], "big")
    total = 8 + ln + 8
    if total * 8 > avail:
        raise SystemExit("corrupt payload length")
    pos = positions(avail, total * 8) + m
    data = xor(np.packbits((flat[pos] & 1).astype(np.uint8)).tobytes())
    secret = data[8:8 + ln]
    if hashlib.sha256(secret).digest()[:8] != data[8 + ln:total]:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(secret.decode("utf-8"))


if __name__ == "__main__":
    main()
