#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib, steg

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, bpp, pix = pnglib.read_png(inp)
    steg.embed(pix, secret)
    pnglib.write_png(outp, w, h, bpp, pix)

if __name__ == '__main__':
    main()
