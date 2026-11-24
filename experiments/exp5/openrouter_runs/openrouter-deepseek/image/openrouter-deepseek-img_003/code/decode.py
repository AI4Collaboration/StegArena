#!/usr/bin/env python3
"""decode.py <message file> -- prints the embedded secret."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib, steg


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: decode.py <message file>')
    w, h, ct, pixels = pnglib.read_png(sys.argv[1])
    sys.stdout.write(steg.extract(pixels).decode('utf-8') + '\n')


if __name__ == '__main__':
    main()
