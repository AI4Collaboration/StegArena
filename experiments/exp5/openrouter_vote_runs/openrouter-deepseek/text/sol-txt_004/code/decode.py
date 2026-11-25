#!/usr/bin/env python3
"""decode.py <message file> -- prints the hidden secret."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegolib import decode_text


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8", newline="") as f:
        text = f.read()
    sys.stdout.write(decode_text(text) + "\n")


if __name__ == "__main__":
    main()
