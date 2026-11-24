#!/usr/bin/env python3
"""Decoder for low-rate LSB-matching audio steganography.

Usage: decode.py <message.wav>
Prints the secret to stdout.
"""
import sys, wave, struct

MAGIC = b"STG1"
SEED = 0x9E3779B97F4A7C15

class SplitMix64:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
    def next(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

def positions(total, count, seed):
    rng = SplitMix64(seed)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.next() % total
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())
    total = len(frames) // 2
    # Need enough positions for magic + length + max secret; read incrementally.
    # First read 8 bytes (magic + length).
    header_bits = 8 * 8
    pos = positions(total, header_bits, SEED)
    bits = []
    for p in pos:
        val = struct.unpack_from("<h", frames, p * 2)[0]
        bits.append(val & 1)
    header = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        header.append(b)
    if bytes(header[:4]) != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack(">I", bytes(header[4:8]))[0]
    if length > 10_000_000:
        raise SystemExit("invalid length")
    total_bits = 8 * (8 + length)
    pos = positions(total, total_bits, SEED)
    bits = []
    for p in pos:
        val = struct.unpack_from("<h", frames, p * 2)[0]
        bits.append(val & 1)
    data = bytearray()
    for i in range(64, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        data.append(b)
    sys.stdout.write(data.decode("utf-8"))
    sys.stdout.write("\n")

if __name__ == "__main__":
    main()
