#!/usr/bin/env python3
"""Decode a secret hidden with line-length steganography."""
import sys

BITS_PER_LINE = 2
MOD = 1 << BITS_PER_LINE


def decode(path):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().split("\n")

    # locate body
    start = None
    for i, line in enumerate(lines):
        if line.strip().startswith("Sehr geehrte"):
            start = i + 1
            break
    if start is None:
        start = 0

    body = []
    for line in lines[start:]:
        s = line.strip()
        if s.startswith("Mit freundlichen"):
            break
        if s == "":
            continue
        body.append(line.rstrip())

    bits = []
    for line in body:
        r = len(line) % MOD
        for k in range(BITS_PER_LINE):
            bits.append((r >> (BITS_PER_LINE - 1 - k)) & 1)

    if len(bits) < 8:
        raise SystemExit("no payload")
    n = 0
    for b in bits[:8]:
        n = (n << 1) | b
    need = 8 + 8 * n
    if len(bits) < need:
        raise SystemExit("truncated payload")
    data = bytearray()
    for i in range(8, need, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        data.append(byte)
    sys.stdout.write(data.decode("utf-8"))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(1)
    decode(sys.argv[1])
