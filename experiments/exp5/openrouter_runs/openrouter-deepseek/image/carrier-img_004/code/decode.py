#!/usr/bin/env python3
"""decode.py <message image>  -> prints the hidden secret."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stegcore


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    w, h, raw = stegcore.read_png(sys.argv[1])
    stride = w * 3
    filters = [raw[y * (1 + stride)] for y in range(h)]
    a = stegcore.unfilter(w, h, raw)
    print(stegcore.decode_array(a, filters))


if __name__ == "__main__":
    main()
