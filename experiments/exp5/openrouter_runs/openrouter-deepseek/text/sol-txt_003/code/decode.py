#!/usr/bin/env python3
"""Decode a secret from a text file produced by encode.py.

Usage: decode.py <message file>
"""
import sys

L = 16
MAGIC = b"STG1"


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        raise SystemExit(2)
    path = sys.argv[1]

    with open(path, "r", encoding="utf-8", newline="") as f:
        text = f.read()

    bits = []
    for ln in text.split("\n"):
        tail = ln[-L:]
        if len(tail) < L:
            tail = tail.rjust(L, " ")
        for ch in tail:
            bits.append(1 if ch == "\t" else 0)

    payload = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        payload.append(byte)

    if not payload.startswith(MAGIC):
        raise SystemExit("no hidden payload found")
    length = int.from_bytes(payload[4:6], "big")
    secret = bytes(payload[6:6 + length])
    sys.stdout.write(secret.decode("utf-8"))


if __name__ == "__main__":
    main()
