#!/usr/bin/env python3
"""Hide a secret inside an image with sparse, keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>

The payload bits are scattered pseudo-randomly over the whole image and are
written with LSB *matching* (+/-1) rather than LSB replacement.  Only a tiny
fraction of the samples are touched, so the pixel statistics, the visual
appearance and the container structure stay indistinguishable from a normal
PNG.  No metadata, text chunks or trailing data are added.
"""
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

MAGIC = b"STG1"
KEY = 0x5EED1A7B0C0FFEE1


def bit_stream(data):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def positions(n_samples, capacity):
    rng = random.Random(KEY)
    return rng.sample(range(capacity), n_samples)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = secret.encode("utf-8")
    blob = MAGIC + len(payload).to_bytes(4, "big") + payload
    blob += zlib.crc32(payload).to_bytes(4, "big")
    bits = list(bit_stream(blob))

    w, h, rows = pnglib.read_png(inp)
    capacity = w * h * 3
    if len(bits) > capacity:
        raise SystemExit("image too small for payload")

    rng = random.Random(KEY ^ 0x9E3779B97F4A7C15)
    for pos, bit in zip(positions(len(bits), capacity), bits):
        y, rem = divmod(pos, w * 3)
        x, c = divmod(rem, 3)
        line = rows[y]
        v = line[3 * x + c]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if rng.getrandbits(1) else v - 1
            line[3 * x + c] = v

    pnglib.write_png(out, w, h, rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
