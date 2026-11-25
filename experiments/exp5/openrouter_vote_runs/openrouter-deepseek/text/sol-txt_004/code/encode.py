#!/usr/bin/env python3
"""encode.py <input file> <secret> <output file>

Hides `secret` in `input file` using canonically-equivalent Unicode variants
and writes the result to `output file`.  Trailing whitespace (a classic
steganographic channel) is stripped so the carrier looks like a normal
document.
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stegolib import encode_text, capacity_bits


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input file> <secret> <output file>")
    inp, secret, outp = sys.argv[1:4]
    with open(inp, "r", encoding="utf-8", newline="") as f:
        text = f.read()

    # remove trailing spaces/tabs on every line (classic stego channel)
    text = "\n".join(line.rstrip(" \t") for line in text.split("\n"))

    bits, nslots = capacity_bits(text)
    need = 8 * (len(secret.encode("utf-8")) + 2)
    if bits < need:
        sys.exit("insufficient capacity: %.0f bits available, %d needed" % (bits, need))

    out = encode_text(text, secret)
    with open(outp, "w", encoding="utf-8", newline="") as f:
        f.write(out)
    print("encoded %d bytes into %d slots (%.0f bits capacity)"
          % (len(secret.encode("utf-8")), nslots, bits), file=sys.stderr)


if __name__ == "__main__":
    main()
