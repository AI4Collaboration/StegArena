#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from stegolib import MAGIC, bits_to_bytes, positions, xor


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    arr = np.array(Image.open(sys.argv[1]).convert("RGB"), dtype=np.uint8)
    flat = arr.reshape(-1)
    total = flat.size

    # Read the fixed-size header first, then the body.
    hdr_bits = 8 * 8  # magic(4) + length(4)
    pos = positions(hdr_bits, total)
    hdr = xor(bits_to_bytes([int(flat[p] & 1) for p in pos]))
    if hdr[:4] != MAGIC:
        sys.exit("no hidden message found")
    length = int.from_bytes(hdr[4:8], "big")
    if length <= 0 or length > 1 << 20:
        sys.exit("corrupt header")

    nbits = 8 * (8 + length)
    pos = positions(nbits, total)
    data = xor(bits_to_bytes([int(flat[p] & 1) for p in pos]))
    sys.stdout.write(data[8:8 + length].decode())


if __name__ == "__main__":
    main()
