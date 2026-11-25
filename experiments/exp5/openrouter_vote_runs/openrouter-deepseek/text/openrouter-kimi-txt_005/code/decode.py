#!/usr/bin/env python3
"""Decode a secret hidden with encode.py (zero-width characters).

Usage: decode.py <message file>
"""
import sys

ZW0 = "\u200b"
ZW1 = "\u200c"


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    text = open(sys.argv[1], encoding="utf-8").read()
    bits = []
    for ch in text:
        if ch == ZW0:
            bits.append(0)
        elif ch == ZW1:
            bits.append(1)
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        out.append(byte)
    sys.stdout.write(out.decode("utf-8", "replace"))


if __name__ == "__main__":
    main()
