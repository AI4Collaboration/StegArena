#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import hashlib
import sys

import numpy as np
from PIL import Image

MAGIC = b"STG1"
KEY = b"quiet-river-2024::carrier-key::v1"


def keystream(n: int, nonce: bytes) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + nonce + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes, nonce: bytes) -> bytes:
    ks = keystream(len(data), nonce)
    return bytes(a ^ b for a, b in zip(data, ks))


def positions(n_pixels: int, count: int) -> np.ndarray:
    rng = np.random.default_rng(int.from_bytes(hashlib.sha256(KEY + b"perm").digest()[:8], "big"))
    perm = rng.permutation(n_pixels)
    return perm[:count]


def main() -> None:
    a = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    flat = a.reshape(-1)
    # header: 8 byte nonce + 8 byte magic/len
    idx = positions(flat.size, 16 * 8)
    bits = (flat[idx] & 1).astype(np.uint8)
    head = np.packbits(bits).tobytes()
    nonce = head[:8]
    dec = xor(head[8:], nonce)
    if dec[:4] != MAGIC:
        raise SystemExit("no payload found")
    n = int.from_bytes(dec[4:8], "big")
    total = 8 + 8 + n
    idx = positions(flat.size, total * 8)
    bits = (flat[idx] & 1).astype(np.uint8)
    raw = np.packbits(bits).tobytes()
    nonce = raw[:8]
    body = xor(raw[8:], nonce)
    if body[:4] != MAGIC:
        raise SystemExit("no payload found")
    n = int.from_bytes(body[4:8], "big")
    sys.stdout.write(body[8:8 + n].decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
