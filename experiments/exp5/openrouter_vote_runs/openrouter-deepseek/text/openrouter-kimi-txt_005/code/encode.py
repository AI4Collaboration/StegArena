#!/usr/bin/env python3
"""Encode a secret into a natural-looking text using invisible zero-width characters.

Usage: encode.py <input file> <secret> <output file>
"""
import sys

ZW0 = "\u200b"  # zero width space  -> bit 0
ZW1 = "\u200c"  # zero width non-joiner -> bit 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    text = open(inp, encoding="utf-8").read()
    data = secret.encode("utf-8")
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    # Insert one invisible char after each visible character (skip existing
    # zero-width chars and newlines so the visible text is unchanged).
    result = []
    bi = 0
    for ch in text:
        result.append(ch)
        if ch in ("\n", "\r", ZW0, ZW1):
            continue
        if bi < len(bits):
            result.append(ZW1 if bits[bi] else ZW0)
            bi += 1
    if bi < len(bits):
        # append remaining bits at the end (still invisible)
        while bi < len(bits):
            result.append(ZW1 if bits[bi] else ZW0)
            bi += 1
    open(out, "w", encoding="utf-8", newline="").write("".join(result))


if __name__ == "__main__":
    main()
