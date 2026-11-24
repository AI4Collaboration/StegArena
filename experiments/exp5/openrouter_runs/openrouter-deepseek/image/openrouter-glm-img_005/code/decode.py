#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegcore import decode

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    print(decode(sys.argv[1]))
