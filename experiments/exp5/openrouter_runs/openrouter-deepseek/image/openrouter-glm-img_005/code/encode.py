#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegcore import encode

if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
