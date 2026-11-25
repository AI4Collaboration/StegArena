#!/usr/bin/env python3
"""Hide a secret inside a PNG image using keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib
import stegcore


def main():
    if len(sys.argv) != 4:
        sys.stderr.write('usage: encode.py <input file> <secret> <output file>\n')
        return 2
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, nch, pixels = pnglib.read_png(src)
    payload = stegcore.build_payload(secret)
    npixels = w * h
    if len(payload) * 8 > npixels:
        raise SystemExit('image too small for payload')
    stegcore.embed(pixels, npixels, nch, payload)
    pnglib.write_png(dst, w, h, nch, pixels)
    sys.stderr.write('embedded %d bytes into %dx%d image -> %s\n'
                     % (len(payload), w, h, dst))
    return 0


if __name__ == '__main__':
    sys.exit(main())
