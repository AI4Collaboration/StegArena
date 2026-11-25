#!/usr/bin/env python3
"""Decoder for the scanline-filter-type steganography produced by encode.py."""
import sys
import struct
import zlib

import numpy as np
from PIL import Image

MAGIC = b"FLT1"


def read_filter_bits(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a PNG")
    i = 8
    idat = bytearray()
    w = h = bd = ct = None
    while i < len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        if typ == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", body[:10])
        elif typ == b"IDAT":
            idat += body
        elif typ == b"IEND":
            break
        i += 12 + ln
    if bd != 8 or ct not in (2, 6):
        raise SystemExit("unsupported PNG format")
    bpp = 3 if ct == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    bits = []
    pos = 0
    for y in range(h):
        f = raw[pos]
        bits.append(f & 1)
        pos += 1 + stride
    return bits


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    bits = read_filter_bits(sys.argv[1])

    def take(n, start):
        out = bytearray()
        for i in range(start, start + n, 8):
            b = 0
            for bit in bits[i:i + 8]:
                b = (b << 1) | bit
            out.append(b)
        return bytes(out)

    header = take(64, 0)
    if header[:4] != MAGIC:
        raise SystemExit("no payload found")
    length = struct.unpack(">I", header[4:8])[0]
    raw = take((8 + length + 4) * 8, 0)
    data = raw[8:8 + length]
    crc = struct.unpack(">I", raw[8 + length:12 + length])[0]
    if crc != (zlib.crc32(data) & 0xFFFFFFFF):
        raise SystemExit("checksum mismatch")
    sys.stdout.write(data.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
