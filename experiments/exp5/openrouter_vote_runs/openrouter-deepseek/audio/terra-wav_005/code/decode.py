#!/usr/bin/env python3
"""Extract a secret hidden by encode.py (LSB matching, encrypted payload)."""
import sys
import wave
import array
import hashlib
import struct

KEY = b"wav-lsb-matching-key-v1"
MAGIC = b"STG1"
EMBED_OFFSET = 441000


def keystream(n):
    out = bytearray()
    i = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + struct.pack("<I", i)).digest()
        i += 1
    return bytes(out[:n])


def xor(data, ks):
    return bytes(a ^ b for a, b in zip(data, ks))


def read_bits(a, start, count):
    bits = []
    for i in range(start, start + count):
        bits.append(a[i] & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        n = w.getnframes()
        raw = w.readframes(n)
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder == "big":
        a.byteswap()

    header = xor(bits_to_bytes(read_bits(a, EMBED_OFFSET, 64)), keystream(8))
    if header[:4] != MAGIC:
        sys.exit("no hidden payload found")
    length = struct.unpack("<I", header[4:8])[0]
    total = 8 + length
    data = xor(bits_to_bytes(read_bits(a, EMBED_OFFSET, total * 8)), keystream(total))
    sys.stdout.write(data[8:8 + length].decode())


if __name__ == "__main__":
    main()
