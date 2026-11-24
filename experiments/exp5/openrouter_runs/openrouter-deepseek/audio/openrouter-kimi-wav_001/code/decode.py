#!/usr/bin/env python3
"""Extract a secret string embedded by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, array, random, zlib

MAGIC = b"STG1"
SEED = 0x5EED_1A2B_3C4D_5E6F


def positions(nsamples: int, count: int):
    rng = random.Random(SEED)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def read_bits(samples, count):
    bits = []
    for pos in positions(len(samples), count):
        bits.append(samples[pos] & 1)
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
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    # header: magic + 4-byte length
    header = bits_to_bytes(read_bits(samples, 8 * 8))
    if header[:4] != MAGIC:
        print("no payload found", file=sys.stderr)
        return 1
    length = int.from_bytes(header[4:8], "big")
    total = 8 + length + 4
    data = bits_to_bytes(read_bits(samples, 8 * total))
    body = data[8:8 + length]
    crc = int.from_bytes(data[8 + length:8 + length + 4], "big")
    if zlib.crc32(body) != crc:
        print("checksum mismatch", file=sys.stderr)
        return 1
    sys.stdout.write(body.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
