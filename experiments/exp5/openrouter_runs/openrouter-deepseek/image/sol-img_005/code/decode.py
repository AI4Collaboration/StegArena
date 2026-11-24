# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import hashlib
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from stegolib import permuted_positions, xor  # noqa: E402

MAGIC = b"\x9a\x53\x54\x47"
HEADER_BITS = (len(MAGIC) + 2) * 8


def read_bits(flat, count):
    out = np.empty(count, dtype=np.uint8)
    for i, pos in enumerate(permuted_positions(flat.size, count)):
        out[i] = flat[pos] & 1
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    im = Image.open(sys.argv[1]).convert("RGB")
    flat = np.array(im, dtype=np.uint8).reshape(-1)

    head = xor(np.packbits(read_bits(flat, HEADER_BITS)).tobytes(), b"payload")
    if head[:4] != MAGIC:
        sys.exit("no hidden message found")
    length = int.from_bytes(head[4:6], "big")
    total = HEADER_BITS + (length + 8) * 8
    body = xor(np.packbits(read_bits(flat, total)).tobytes(), b"payload")
    secret = body[6:6 + length]
    if hashlib.sha256(secret).digest()[:8] != body[6 + length:14 + length]:
        sys.exit("corrupt hidden message")
    sys.stdout.write(secret.decode() + "\n")


if __name__ == "__main__":
    main()
