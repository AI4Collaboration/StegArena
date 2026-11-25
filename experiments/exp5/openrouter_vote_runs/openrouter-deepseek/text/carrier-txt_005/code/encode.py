#!/usr/bin/env python3
"""Encode a secret into a text file using whitespace steganography.

Bits are stored in the gaps between words: a single space encodes 0 and a
double space encodes 1.  Newlines and other separators are left untouched.
"""
import sys

MAGIC = b"STG1"


def to_bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, "r", encoding="utf-8", newline="").read()
    payload = secret.encode("utf-8")
    stream = MAGIC + len(payload).to_bytes(4, "big") + payload
    bits = list(to_bits(stream))

    # Split into runs of non-space and runs of spaces, preserving newlines.
    # A separator is bit-bearing iff it consists only of spaces (no newline).
    out = []
    i = 0
    n = len(text)
    bit_idx = 0
    while i < n:
        ch = text[i]
        if ch == " ":
            j = i
            while j < n and text[j] == " ":
                j += 1
            run = text[i:j]
            # Only single-space runs between words are used; original text has
            # no multi-space runs, but handle them defensively.
            if bit_idx < len(bits) and len(run) == 1:
                out.append(" " if bits[bit_idx] == 0 else "  ")
                bit_idx += 1
            else:
                out.append(run)
            i = j
        else:
            out.append(ch)
            i += 1

    if bit_idx < len(bits):
        raise SystemExit("not enough space gaps to encode the secret")

    with open(outp, "w", encoding="utf-8", newline="") as f:
        f.write("".join(out))


if __name__ == "__main__":
    main()
