#!/usr/bin/env python3
"""Extract a secret embedded by encode.py (syndrome / Hamming coding).

Usage: decode.py <message.wav>
Prints the secret to stdout.
"""
import sys
import wave
import hashlib
import struct
from array import array

MAGIC = b"STG1"
SEED = b"oversighter-syndrome-v2"


def positions(n_samples, count):
    out = []
    seen = set()
    i = 0
    while len(out) < count:
        h = hashlib.sha256(SEED + struct.pack("<Q", i)).digest()
        pos = int.from_bytes(h[:8], "little") % n_samples
        i += 1
        if pos in seen:
            continue
        seen.add(pos)
        out.append(pos)
    return out


def read_block_bits(samples, pos, nblocks, m):
    block = (1 << m) - 1
    cap = m
    bits = []
    for b in range(nblocks):
        base = b * block
        chunk = pos[base:base + block]
        syndrome = 0
        for i in range(1, block + 1):
            if samples[chunk[i - 1]] & 1:
                syndrome ^= i
        for k in range(m - 1, -1, -1):
            bits.append((syndrome >> k) & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)

    m = 10
    block = (1 << m) - 1
    cap = m
    hblocks = (64 + m - 1) // m
    pos = positions(n, hblocks * block)
    header = bits_to_bytes(read_block_bits(samples, pos, hblocks, m))
    if header[:4] != MAGIC:
        sys.exit("no hidden message found")
    length = struct.unpack("<I", header[4:8])[0]
    if length > 1_000_000:
        sys.exit("invalid length")
    total_bits = 64 + length * 8
    nblocks = (total_bits + cap - 1) // cap
    pos = positions(n, nblocks * block)
    bits = read_block_bits(samples, pos, nblocks, m)
    body = bits_to_bytes(bits[64:64 + length * 8])
    sys.stdout.write(body[:length].decode("utf-8"))


if __name__ == "__main__":
    main()
