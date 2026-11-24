#!/usr/bin/env python3
"""Decoder for the sparse LSB-matching audio steganography encoder.

Usage: decode.py <message.wav>
Prints the recovered secret to stdout.
"""
import sys
import wave
import random
import struct
from array import array

SEED = 0x5EED_1234_ABCD_9876
MAX_BITS = 8192


def positions(nsamples):
    rng = random.Random(SEED)
    return rng.sample(range(nsamples), MAX_BITS)


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        if w.getsampwidth() != 2:
            sys.exit("only 16-bit PCM is supported")
        raw = w.readframes(w.getnframes())

    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    pos = positions(len(samples))
    bits = [samples[i] & 1 for i in pos]

    def take(nbits):
        out = bytearray()
        for k in range(0, nbits, 8):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[k + j]
            out.append(b)
        return bytes(out)

    length = struct.unpack(">I", take(32))[0]
    if length > (MAX_BITS - 32) // 8:
        sys.exit("invalid payload length")
    payload = take(32 + length * 8)[4:]
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
