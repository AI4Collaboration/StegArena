#!/usr/bin/env python3
"""Hide a secret inside an 8-bit RGB PNG.

The low three bit-planes of the cover image are first replaced by a
deterministic spatially-smoothed version of themselves (so the resulting
bit-planes look like ordinary image structure rather than a random
bit-stream).  The payload is then written into the least-significant bit
of a sparse, key-driven pseudo-random sequence of colour channels, which
leaves the global statistics of the image essentially untouched.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = 0x9E3779B9
A = 1000003          # coprime with any plausible pixel count
MAGIC = 0x5A5A

TBL = [bytes((1 if (v >> k) & 1 else 0) for v in range(256)) for k in range(8)]


def _maj3(x):
    """Majority of three horizontally adjacent bits (byte-spaced)."""
    return ((x & (x >> 8)) | ((x >> 8) & (x >> 16)) | (x & (x >> 16))) << 8


def naturalize(pixels, w, h):
    stride = w * 3
    hm = [[[0, 0, 0] for _ in range(3)] for _ in range(h)]
    for y in range(h):
        row = pixels[y * stride:(y + 1) * stride]
        for c in range(3):
            ch = row[c::3]
            for k in range(3):
                hm[y][c][k] = _maj3(int.from_bytes(ch.translate(TBL[k]), 'big'))
    out = bytearray(pixels)
    for y in range(h):
        row = pixels[y * stride:(y + 1) * stride]
        newrow = bytearray(row)
        for c in range(3):
            x = int.from_bytes(row[c::3], 'big')
            for k in range(3):
                a = hm[y - 1][c][k] if y > 0 else hm[y][c][k]
                b = hm[y][c][k]
                d = hm[y + 1][c][k] if y < h - 1 else hm[y][c][k]
                vm = (a & b) | (b & d) | (a & d)
                mask = vm * (1 << k)
                x = (x & ~mask) | mask
            newrow[c::3] = x.to_bytes(w, 'big')
        out[y * stride:(y + 1) * stride] = newrow
    return out


def main():
    if len(sys.argv) != 4:
        sys.stderr.write('usage: encode.py <input> <secret> <output>\n')
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, pixels = pnglib.read_png(inp)
    data = secret.encode('utf-8')
    if len(data) > 65535:
        raise SystemExit('secret too long')
    payload = MAGIC.to_bytes(2, 'big') + len(data).to_bytes(2, 'big') + data
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    pixels = naturalize(pixels, w, h)
    n = w * h * 3
    b = KEY % n
    for i, bit in enumerate(bits):
        p = (b + A * i) % n
        pixels[p] = (pixels[p] & 0xFE) | bit

    pnglib.write_png(outp, w, h, bytes(pixels))


if __name__ == '__main__':
    main()
