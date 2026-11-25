#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

MAGIC = b"STG1"
KEY = 0x5EED1A7B0C0FFEE1


def positions(n_samples, capacity):
    rng = random.Random(KEY)
    return rng.sample(range(capacity), n_samples)


def read_bits(rows, w, n_bits):
    capacity = w * len(rows) * 3
    out = bytearray()
    cur = 0
    n = 0
    for pos in positions(n_bits, capacity):
        y, rem = divmod(pos, w * 3)
        x, c = divmod(rem, 3)
        cur = (cur << 1) | (rows[y][3 * x + c] & 1)
        n += 1
        if n == 8:
            out.append(cur)
            cur = 0
            n = 0
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    w, h, rows = pnglib.read_png(sys.argv[1])
    head = read_bits(rows, w, 64)
    if head[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    length = int.from_bytes(head[4:8], "big")
    body = read_bits(rows, w, 64 + length * 8 + 32)
    payload = body[8:8 + length]
    crc = int.from_bytes(body[8 + length:12 + length], "big")
    if zlib.crc32(payload) != crc:
        raise SystemExit("corrupt payload")
    sys.stdout.write(payload.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
