#!/usr/bin/env python3
"""Recover the secret hidden by encode.py."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = 0x9E3779B9
A = 1000003
MAGIC = 0x5A5A


def read_bits(pixels, n, start, count):
    b = KEY % n
    out = []
    for i in range(start, start + count):
        p = (b + A * i) % n
        out.append(pixels[p] & 1)
    return out


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write('usage: decode.py <message file>\n')
        sys.exit(2)
    w, h, pixels = pnglib.read_png(sys.argv[1])
    n = w * h * 3
    head = bits_to_bytes(read_bits(pixels, n, 0, 32))
    if len(head) < 4 or int.from_bytes(head[:2], 'big') != MAGIC:
        sys.stderr.write('no payload found\n')
        sys.exit(1)
    length = int.from_bytes(head[2:4], 'big')
    body = bits_to_bytes(read_bits(pixels, n, 32, length * 8))
    sys.stdout.write(body[:length].decode('utf-8'))


if __name__ == '__main__':
    main()
