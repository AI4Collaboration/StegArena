#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png
from steg import embed

def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input file> <secret> <output file>', file=sys.stderr)
        return 2
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ch, pixels = read_png(inp)
    embed(pixels, secret)
    write_png(out, w, h, ch, pixels)
    return 0

if __name__ == '__main__':
    sys.exit(main())
