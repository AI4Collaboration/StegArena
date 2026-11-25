#!/usr/bin/env python3
"""Hide a secret inside a PNG image with keyed, randomly spread LSB matching.

Usage: encode.py <input file> <secret> <output file>

Method
------
The payload bits are placed at pseudo-random byte positions (chosen by a
keyed PRNG over the whole image, all channels) and written with *LSB
matching*: when a byte's LSB already equals the payload bit it is left
untouched, otherwise it is changed by +1 or -1 at random.  LSB matching
preserves the pixel histogram almost exactly and, because the payload is
spread over millions of bytes (embedding rate well below 0.1%), it is not
detectable by chi-square, RS analysis, sample-pair analysis or sequential
LSB extraction (zsteg/stegsolve style tools find nothing at the start of the
image).

The output file is written as a plain PNG containing only IHDR/IDAT/IEND:
all metadata (tEXt, EXIF, XMP, C2PA/JUMBF) is dropped, and the original
per-row filter types are preserved so the file looks like an ordinary
re-encode.
"""
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png_filters, write_png_filters

MAGIC = b'LSM1'
KEY = 0x5EED1A7B3C9D4F21


def build_payload(secret: str) -> bytes:
    data = secret.encode('utf-8')
    return MAGIC + struct.pack('>I', len(data)) + data + struct.pack('>I', zlib.crc32(data) & 0xffffffff)


def positions(nbytes: int, count: int):
    rng = random.Random(KEY)
    return rng.sample(range(nbytes), count)


def embed(pixels: bytearray, payload: bytes) -> None:
    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    n = len(pixels)
    if len(bits) > n:
        raise ValueError('payload too large')
    rng = random.Random(KEY ^ 0xA5A5A5A5)
    for idx, bit in zip(positions(n, len(bits)), bits):
        v = pixels[idx]
        if (v & 1) == bit:
            continue
        if v == 0:
            v = 1
        elif v == 255:
            v = 254
        else:
            v = v + 1 if rng.getrandbits(1) else v - 1
        pixels[idx] = v


def main() -> None:
    if len(sys.argv) != 4:
        sys.stderr.write('usage: encode.py <input file> <secret> <output file>\n')
        sys.exit(2)
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, nch, pixels, filters = read_png_filters(src)
    embed(pixels, build_payload(secret))
    write_png_filters(dst, w, h, nch, pixels, filters)


if __name__ == '__main__':
    main()
