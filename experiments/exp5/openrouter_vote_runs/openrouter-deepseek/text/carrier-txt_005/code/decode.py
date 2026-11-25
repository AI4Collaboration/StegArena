#!/usr/bin/env python3
"""Decode a secret hidden by encode.py."""
import sys

MAGIC = b"STG1"


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    text = open(sys.argv[1], "r", encoding="utf-8", newline="").read()
    bits = []
    i = 0
    n = len(text)
    while i < n:
        if text[i] == " ":
            j = i
            while j < n and text[j] == " ":
                j += 1
            run = text[i:j]
            if len(run) == 1:
                bits.append(0)
            elif len(run) == 2:
                bits.append(1)
            # longer runs are not bit-bearing
            i = j
        else:
            i += 1

    # Convert bits to bytes
    data = bytearray()
    for k in range(0, len(bits) - 7, 8):
        b = 0
        for bit in bits[k:k + 8]:
            b = (b << 1) | bit
        data.append(b)

    if not data.startswith(MAGIC):
        raise SystemExit("no hidden message found")
    length = int.from_bytes(data[4:8], "big")
    payload = bytes(data[8:8 + length])
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
