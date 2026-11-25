#!/usr/bin/env python3
"""Recover a secret hidden by encode.py (keyed LSB matching)."""
import sys
import wave
import array
import random
import struct

MAGIC = b"STG1"
PAYLOAD_BYTES = 128
SEED = 0x9E3779B97F4A7C15


def positions(n, k):
    rng = random.Random(SEED)
    return rng.sample(range(n), k)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())

    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    nbits = PAYLOAD_BYTES * 8
    pos = positions(len(samples), nbits)
    bits = [samples[p] & 1 for p in pos]

    payload = bytearray()
    for i in range(0, nbits, 8):
        byte = 0
        for j in range(8):
            byte |= bits[i + j] << j
        payload.append(byte)

    if bytes(payload[:4]) != MAGIC:
        sys.exit("no hidden message found")
    length = struct.unpack("<H", bytes(payload[4:6]))[0]
    secret = bytes(payload[6:6 + length]).decode("utf-8")
    sys.stdout.write(secret + "\n")


if __name__ == "__main__":
    main()
