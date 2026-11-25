#!/usr/bin/env python3
"""Extract a secret embedded by encode.py.

Usage: decode.py <message file>
"""
import sys

ZW = {"\u200b": 0, "\u200c": 1}


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    bits = [ZW[ch] for ch in text if ch in ZW]
    if len(bits) < 32:
        sys.exit("no hidden payload found")
    nbytes = len(bits) // 8
    data = bytearray()
    for i in range(nbytes):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i * 8 + j]
        data.append(b)
    length = int.from_bytes(data[:4], "big")
    if length > len(data) - 4:
        sys.exit("corrupt payload")
    sys.stdout.write(data[4:4 + length].decode("utf-8"))


if __name__ == "__main__":
    main()
