#!/usr/bin/env python3
"""Recover the secret hidden by encode.py."""
import sys
import wave
import random
import struct
from array import array

KEY = "a7f3c1e9d24b8065f1c3a95e7b2d4086"
MAGIC = b"STG1"


def bit_positions(nsamples, key=KEY):
    rng = random.Random(key)
    used = set()
    while True:
        p = rng.randrange(nsamples)
        if p in used:
            continue
        used.add(p)
        yield p


def read_bits(samples, gen, count):
    out = bytearray()
    byte = 0
    for i in range(count):
        idx = next(gen)
        byte = (byte << 1) | (samples[idx] & 1)
        if i % 8 == 7:
            out.append(byte)
            byte = 0
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())

    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    gen = bit_positions(len(samples))
    header = read_bits(samples, gen, 64)
    if header[:4] != MAGIC:
        sys.exit("no payload found")
    length = struct.unpack(">I", header[4:8])[0]
    if length > 1 << 20:
        sys.exit("bad length")
    payload = read_bits(samples, gen, length * 8)
    sys.stdout.write(payload.decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
