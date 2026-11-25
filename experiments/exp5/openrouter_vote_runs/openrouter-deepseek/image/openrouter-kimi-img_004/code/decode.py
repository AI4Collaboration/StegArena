#!/usr/bin/env python3
"""Decode a secret from an image produced by encode.py.

Usage: decode.py <message file>
"""
import sys
import numpy as np
from PIL import Image

SEED = 0x5EED1A2B3C4D5E6F
MAGIC = b"FLAG1"


def keystream(n, seed):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 256, size=n, dtype=np.uint8)


def permutation(n, seed):
    return np.random.default_rng(seed).permutation(n)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    im = Image.open(sys.argv[1]).convert("RGB")
    flat = np.array(im, dtype=np.uint8).reshape(-1)
    n = flat.size
    perm = permutation(n, SEED)

    hdr_len = len(MAGIC) + 4
    hdr_bits = hdr_len * 8
    raw = np.packbits((flat[perm[:hdr_bits]] & 1).astype(np.uint8)).tobytes()
    hdr = bytes(b ^ k for b, k in zip(raw, keystream(hdr_len, SEED ^ 0x3333)))
    if hdr[: len(MAGIC)] != MAGIC:
        print("no payload found", file=sys.stderr)
        sys.exit(1)
    length = int.from_bytes(hdr[len(MAGIC):], "big")
    total_bits = hdr_bits + length * 8
    if total_bits > n:
        print("corrupt payload", file=sys.stderr)
        sys.exit(1)
    raw = np.packbits((flat[perm[:total_bits]] & 1).astype(np.uint8)).tobytes()
    data = bytes(b ^ k for b, k in zip(raw, keystream(len(raw), SEED ^ 0x3333)))
    sys.stdout.write(data[hdr_len: hdr_len + length].decode() + "\n")


if __name__ == "__main__":
    main()
