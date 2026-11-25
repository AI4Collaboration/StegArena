#!/usr/bin/env python3
"""Decode a secret hidden in trailing whitespace by encode.py.

Usage: decode.py <message file>
"""
import sys

BITS_PER_LINE = 3


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    bits = []
    for line in text.split("\n"):
        if line.strip() == "":
            continue
        n = len(line) - len(line.rstrip(" "))
        value = n % (1 << BITS_PER_LINE)
        for shift in range(BITS_PER_LINE - 1, -1, -1):
            bits.append((value >> shift) & 1)

    if len(bits) < 32:
        raise SystemExit("no hidden payload found")

    idx = 0

    def take(nbits):
        nonlocal idx
        val = 0
        for _ in range(nbits):
            val = (val << 1) | bits[idx]
            idx += 1
        return val

    length = take(32)
    if length < 0 or length > (len(bits) - idx) // 8:
        raise SystemExit("corrupt hidden payload")
    data = bytes(take(8) for _ in range(length))
    sys.stdout.write(data.decode("utf-8"))


if __name__ == "__main__":
    main()
