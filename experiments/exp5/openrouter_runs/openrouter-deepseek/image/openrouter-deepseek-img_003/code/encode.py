#!/usr/bin/env python3
"""encode.py <input file> <secret> <output file>

Embeds the secret into the PNG carrier with sparse LSB matching and writes a
clean, freshly encoded PNG (no provenance/metadata chunks, no trailing data).
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib, steg


def main():
    if len(sys.argv) != 4:
        sys.exit('usage: encode.py <input file> <secret> <output file>')
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ct, pixels = pnglib.read_png(src)
    if ct not in (2, 6):
        # normalise to RGB so the carrier has plenty of samples
        nch = {0: 1, 4: 2}[ct]
        rgb = bytearray()
        for i in range(0, len(pixels), nch):
            g = pixels[i]
            rgb += bytes((g, g, g)) if nch == 1 else bytes((g, g, g))
        pixels, ct = bytes(rgb), 2
    marked = steg.embed(pixels, secret.encode('utf-8'))
    pnglib.write_png(dst, w, h, ct, marked)


if __name__ == '__main__':
    main()
