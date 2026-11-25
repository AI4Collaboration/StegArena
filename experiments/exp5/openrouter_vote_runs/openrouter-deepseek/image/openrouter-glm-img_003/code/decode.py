#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib
import stegcore


def main():
    if len(sys.argv) != 2:
        sys.stderr.write('usage: decode.py <message file>\n')
        return 2
    w, h, nch, pixels = pnglib.read_png(sys.argv[1])
    secret = stegcore.extract(pixels, w * h, nch)
    sys.stdout.write(secret + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
