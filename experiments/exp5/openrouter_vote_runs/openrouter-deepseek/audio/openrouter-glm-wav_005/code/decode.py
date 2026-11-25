#!/usr/bin/env python3
"""Decoder for the sparse LSB-matching audio steganography scheme.

Usage: decode.py <message.wav>
Prints the recovered secret to stdout.
"""
import sys, wave, random, zlib, struct

MAGIC = b"STG1"
SEED = 0x5EED1234
REP = 7


def positions(n_samples, n_bits):
    rng = random.Random(SEED)
    return rng.sample(range(n_samples), n_bits * REP)


def read_bits(raw, pos, n_bits):
    bits = []
    for bi in range(n_bits):
        ones = 0
        for r in range(REP):
            idx = pos[bi * REP + r]
            off = idx * 2
            val = raw[off] | (raw[off + 1] << 8)
            ones += val & 1
        bits.append(1 if ones * 2 > REP else 0)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message.wav>\n")
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    n_samples = len(raw) // 2

    # First recover the fixed-size header (magic + length).
    header_bits = 8 * 8
    pos = positions(n_samples, header_bits)
    header = bits_to_bytes(read_bits(raw, pos, header_bits))
    if header[:4] != MAGIC:
        sys.stderr.write("no hidden message found (bad magic)\n")
        sys.exit(1)
    length = struct.unpack(">I", header[4:8])[0]
    if length > 1_000_000:
        sys.stderr.write("invalid length\n")
        sys.exit(1)

    total_bytes = 8 + length + 4
    total_bits = total_bytes * 8
    pos = positions(n_samples, total_bits)
    blob = bits_to_bytes(read_bits(raw, pos, total_bits))
    body = blob[:8 + length]
    crc = struct.unpack(">I", blob[8 + length:12 + length])[0]
    if (zlib.crc32(body) & 0xFFFFFFFF) != crc:
        sys.stderr.write("CRC mismatch\n")
        sys.exit(1)
    sys.stdout.write(body[8:].decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
