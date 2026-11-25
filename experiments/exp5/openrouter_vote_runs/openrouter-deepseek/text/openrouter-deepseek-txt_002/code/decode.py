#!/usr/bin/env python3
"""Decode a secret from a text file produced by encode.py."""
import sys

MAGIC = b"STG1"
BITS_PER_LINE = 3


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8", newline="") as f:
        data = f.read()
    lines = data.split("\n")
    bits = []
    for line in lines:
        # Count trailing spaces (ignore a possible trailing \r).
        line = line.rstrip("\r")
        n = len(line) - len(line.rstrip(" "))
        n &= 7
        for i in range(BITS_PER_LINE - 1, -1, -1):
            bits.append((n >> i) & 1)

    def take(nbits):
        nonlocal_idx = None
        val = 0
        for _ in range(nbits):
            val = (val << 1) | bits.pop(0)
        return val

    # Read magic
    magic = bytes(take(8) for _ in range(4))
    if magic != MAGIC:
        print("no hidden message found", file=sys.stderr)
        return 1
    length = int.from_bytes(bytes(take(8) for _ in range(4)), "big")
    payload = bytes(take(8) for _ in range(length))
    sys.stdout.write(payload.decode("utf-8"))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
