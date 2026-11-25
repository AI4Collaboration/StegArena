#!/usr/bin/env python3
"""Recover the secret hidden in the line lengths of the letter body."""
import sys

SALUTATION = "Sehr geehrte Kolleginnen und Kollegen,"
CLOSING = "Mit freundlichen Grüßen"


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        lines = f.read().replace("\r\n", "\n").split("\n")

    try:
        si = lines.index(SALUTATION)
        ci = lines.index(CLOSING)
    except ValueError:
        raise SystemExit("message does not have the expected structure")

    bits = []
    for block in "\n".join(lines[si + 1:ci]).split("\n\n"):
        blines = [ln for ln in block.split("\n") if ln.strip()]
        # the last line of each paragraph is not used for data
        for line in blines[:-1]:
            v = len(line) % 4
            bits.append((v >> 1) & 1)
            bits.append(v & 1)

    if len(bits) < 16:
        raise SystemExit("not enough data")
    n = 0
    for b in bits[:16]:
        n = (n << 1) | b
    if len(bits) < 16 + 8 * n:
        raise SystemExit("truncated payload")
    data = bytearray()
    for i in range(n):
        byte = 0
        for b in bits[16 + 8 * i: 16 + 8 * (i + 1)]:
            byte = (byte << 1) | b
        data.append(byte)
    sys.stdout.write(data.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
