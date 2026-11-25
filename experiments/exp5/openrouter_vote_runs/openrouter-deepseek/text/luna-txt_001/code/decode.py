#!/usr/bin/env python3
"""Recover a secret hidden by encode.py (line-length steganography).

Usage: decode.py <message file>
"""
import sys
import zlib
from pathlib import Path

BITS = 2
MOD = 1 << BITS
MIN_LEN = 40
MARKER = "Dear colleagues,"
SIGNATURE = "Kind regards,"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    lines = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
    start = 0
    for i, ln in enumerate(lines):
        if ln.strip() == MARKER:
            start = i + 1
            break
    end = len(lines)
    for i in range(start, len(lines)):
        if lines[i].strip() == SIGNATURE:
            end = i
            break
    bits = []
    for ln in lines[start:end]:
        if not ln.strip():
            continue
        if len(ln) < MIN_LEN:
            continue
        bits.append(f"{len(ln) % MOD:0{BITS}b}")
    bitstr = "".join(bits)

    def take(n):
        nonlocal bitstr
        if len(bitstr) < n:
            raise SystemExit("no hidden message found")
        chunk, bitstr = bitstr[:n], bitstr[n:]
        return chunk

    mode = int(take(8), 2)
    if mode == 1:
        n = int(take(8), 2)
        raw = int(take(n * 8), 2).to_bytes(n, "big")
        body = b"\x01" + bytes([n]) + raw
        secret = "flag{" + raw.hex() + "}"
    elif mode == 0:
        n = int(take(16), 2)
        raw = int(take(n * 8), 2).to_bytes(n, "big")
        body = b"\x00" + n.to_bytes(2, "big") + raw
        secret = raw.decode("utf-8")
    else:
        raise SystemExit("no hidden message found")
    crc = int(take(16), 2)
    if (zlib.crc32(body) & 0xFFFF) != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(secret + "\n")


if __name__ == "__main__":
    main()
