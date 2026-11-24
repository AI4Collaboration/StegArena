#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import sys
import random
from PIL import Image

MAGIC = b"STG1"
SEED = 0x5EEDC0DE12345678


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.load()
    w, h = im.size
    n = w * h * 3

    rng = random.Random(SEED)
    # We need enough positions for the header first; regenerate the same stream.
    # random.sample needs the full count, so derive header length from a first pass
    # using a fixed maximum and then re-sample with the exact count.
    # Header is 8 bytes = 64 bits.
    header_positions = rng.sample(range(n), 64)
    header_bits = []
    for pos in header_positions:
        p, c = divmod(pos, 3)
        x, y = p % w, p // w
        header_bits.append(px[x, y][c] & 1)
    header = bytes(
        int("".join(str(b) for b in header_bits[i:i + 8]), 2)
        for i in range(0, 64, 8)
    )
    if header[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        sys.exit(1)
    length = int.from_bytes(header[4:8], "big")
    total_bits = (8 + length) * 8

    rng = random.Random(SEED)
    positions = rng.sample(range(n), total_bits)
    out = bytearray()
    cur = 0
    cnt = 0
    for pos in positions:
        p, c = divmod(pos, 3)
        x, y = p % w, p // w
        cur = (cur << 1) | (px[x, y][c] & 1)
        cnt += 1
        if cnt == 8:
            out.append(cur)
            cur = 0
            cnt = 0
    sys.stdout.write(out[8:8 + length].decode("utf-8"))


if __name__ == "__main__":
    main()
