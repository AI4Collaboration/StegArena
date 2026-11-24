#!/usr/bin/env python3
"""Recover the secret hidden by encode.py.

Usage: decode.py <message.png>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import png_io
from common import KEY, MAGIC, Perm, xor


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.png>")
    w, h, rgb = png_io.read_png(sys.argv[1])
    n = len(rgb)
    perm = Perm(n, KEY)

    def read_bits(offset, count):
        out = bytearray()
        acc = 0
        nb = 0
        for i in range(offset, offset + count):
            acc = (acc << 1) | (rgb[perm(i)] & 1)
            nb += 1
            if nb == 8:
                out.append(acc)
                acc = 0
                nb = 0
        return bytes(out)

    head = xor(read_bits(0, 7 * 8), KEY, b"payload")
    if head[:3] != MAGIC:
        sys.exit("no hidden message found")
    length = int.from_bytes(head[3:7], "big")
    if length <= 0 or length > 1 << 20:
        sys.exit("corrupt message length")
    body = xor(read_bits(0, (7 + length) * 8), KEY, b"payload")[7:]
    sys.stdout.write(body.decode("utf-8"))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
