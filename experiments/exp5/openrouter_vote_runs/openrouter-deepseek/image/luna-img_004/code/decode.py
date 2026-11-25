#!/usr/bin/env python3
"""Extract the secret hidden by encode.py.

Usage: decode.py <message file>
Prints the secret to standard output.
"""
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png
from encode import MAGIC, positions


def extract(pixels, count):
    out = bytearray()
    byte = 0
    n = 0
    for idx in positions(len(pixels), count):
        byte = (byte << 1) | (pixels[idx] & 1)
        n += 1
        if n == 8:
            out.append(byte)
            byte = 0
            n = 0
    return bytes(out)


def main() -> None:
    if len(sys.argv) != 2:
        sys.stderr.write('usage: decode.py <message file>\n')
        sys.exit(2)
    w, h, nch, pixels = read_png(sys.argv[1])
    head = extract(pixels, 64)
    if head[:4] != MAGIC:
        sys.stderr.write('no hidden payload found\n')
        sys.exit(1)
    length = struct.unpack('>I', head[4:8])[0]
    total = 8 + length + 4
    if total * 8 > len(pixels):
        sys.stderr.write('corrupt payload length\n')
        sys.exit(1)
    raw = extract(pixels, total * 8)
    data = raw[8:8 + length]
    crc = struct.unpack('>I', raw[8 + length:12 + length])[0]
    if crc != (zlib.crc32(data) & 0xffffffff):
        sys.stderr.write('checksum mismatch\n')
        sys.exit(1)
    sys.stdout.write(data.decode('utf-8') + '\n')


if __name__ == '__main__':
    main()
