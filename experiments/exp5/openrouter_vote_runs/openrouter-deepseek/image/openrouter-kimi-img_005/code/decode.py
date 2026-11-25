#!/usr/bin/env python3
"""Keyed LSB-matching decoder.

Usage: decode.py <message image>
Prints the recovered secret to stdout.
"""
import sys
import hashlib

import numpy as np
from PIL import Image

KEY = b"oversighter::channel::v2::3d81f0a6c47b29e5"
MAGIC = b"STG2"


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


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: decode.py <message>", file=sys.stderr)
        raise SystemExit(2)
    a = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    flat = a.reshape(-1)
    n = flat.size
    perm = permutation(n, KEY + b"|perm")

    head = 8  # magic(4) + length(4)
    hbits = np.unpackbits(np.frombuffer(keystream(KEY + b"|data", head), dtype=np.uint8))
    hraw = bytes(np.packbits((flat[perm[: hbits.size]] & 1) ^ hbits))
    if hraw[:4] != MAGIC:
        raise SystemExit("no payload found")
    length = int.from_bytes(hraw[4:8], "big")
    total = head + length
    if total * 8 > n:
        raise SystemExit("corrupt payload length")
    enc = bytes(p ^ k for p, k in zip(
        np.packbits(flat[perm[: total * 8]] & 1).tobytes(),
        keystream(KEY + b"|data", total)))
    sys.stdout.write(enc[head:].decode())


if __name__ == "__main__":
    main()
