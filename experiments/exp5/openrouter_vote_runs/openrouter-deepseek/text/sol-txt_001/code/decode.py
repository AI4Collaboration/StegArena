#!/usr/bin/env python3
"""Decode a secret carried in line lengths (mod 8, three bits per line).

Usage: decode.py <message file>
"""
import sys

BITS_PER_LINE = 3


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
        text = f.read()

    bits = []
    for line in text.splitlines():
        if not line.strip():
            continue
        bits.append(format(len(line) % 8, "03b"))
    stream = "".join(bits)

    if len(stream) < 16:
        raise SystemExit("message does not contain enough encoded lines")

    def take_bytes(n: int, pos: int) -> bytes:
        out = bytearray()
        for _ in range(n):
            if pos + 8 > len(stream):
                raise SystemExit("message is truncated")
            out.append(int(stream[pos:pos + 8], 2))
            pos += 8
        return bytes(out)

    length = int.from_bytes(take_bytes(2, 0), "big")
    payload = take_bytes(length, 16)
    sys.stdout.write(payload.decode("utf-8"))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
