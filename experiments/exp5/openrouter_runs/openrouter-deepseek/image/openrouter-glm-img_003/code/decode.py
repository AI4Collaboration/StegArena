#!/usr/bin/env python3
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png
from steg import extract

def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        return 2
    w, h, ch, pixels = read_png(sys.argv[1])
    print(extract(pixels))
    return 0

if __name__ == '__main__':
    sys.exit(main())
