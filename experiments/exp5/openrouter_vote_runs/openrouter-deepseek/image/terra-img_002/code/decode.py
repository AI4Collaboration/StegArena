#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib, steg

def main():
    w, h, bpp, pix = pnglib.read_png(sys.argv[1])
    sys.stdout.write(steg.extract(pix) + '\n')

if __name__ == '__main__':
    main()
