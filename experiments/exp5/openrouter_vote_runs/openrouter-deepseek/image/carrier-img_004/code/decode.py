#!/usr/bin/env python3
"""Decode a secret hidden with LSB matching.

Usage: decode.py <message file>
Prints the secret to stdout.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image
from stegcore import MAGIC, bytes_of, parse_payload, positions


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.tobytes()
    total = len(px)

    hdr = bytes_of([px[p] & 1 for p in positions(total, 64)])
    if hdr[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    n = int.from_bytes(hdr[4:8], "big")
    if n > total:
        raise SystemExit("corrupt payload length")
    data = bytes_of([px[p] & 1 for p in positions(total, (8 + n) * 8)])
    sys.stdout.write(parse_payload(data).decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
