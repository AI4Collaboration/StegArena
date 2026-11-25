#!/usr/bin/env python3
"""Recover a secret hidden by encode.py (parity of line lengths)."""
import sys

MINLEN, MAXLEN = 60, 79


def extract_bits(text: str) -> list[int]:
    lines = text.split("\n")
    bits = []
    for k, line in enumerate(lines):
        if not line.strip():
            continue
        nxt = lines[k + 1] if k + 1 < len(lines) else ""
        if nxt.strip() == "":  # paragraph-final line: not a carrier
            continue
        n = len(line)
        if MINLEN <= n <= MAXLEN:
            bits.append(n % 2)
    return bits


def bits_to_bytes(bits: list[int]) -> bytes:
    out = bytearray()
    for k in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[k:k + 8]:
            byte = (byte << 1) | b
        out.append(byte)
    return bytes(out)


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8", newline="") as f:
        text = f.read()
    bits = extract_bits(text)
    body = bits_to_bytes(bits[:256])
    if len(body) != 32:
        sys.exit("not enough carrier lines")
    sys.stdout.write("flag{" + body.hex() + "}")


if __name__ == "__main__":
    main()
