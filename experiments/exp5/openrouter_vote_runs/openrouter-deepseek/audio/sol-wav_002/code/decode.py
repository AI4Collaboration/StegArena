#!/usr/bin/env python3
"""Recover the secret embedded by encode.py and print it to stdout."""
import sys
import wave
import struct
from array import array
from math import gcd

MASK = (1 << 64) - 1
SEED_DATA = 0x1234567890ABCDEF
STEP = 7919
OFFSET = 104729


def splitmix64(state):
    state = (state + 0x9E3779B97F4A7C15) & MASK
    z = state
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK
    return state, z ^ (z >> 31)


class BitStream:
    def __init__(self, seed):
        self.state = seed
        self.buf = 0
        self.nbits = 0

    def bit(self):
        if self.nbits == 0:
            self.state, v = splitmix64(self.state)
            self.buf = v
            self.nbits = 64
        b = self.buf & 1
        self.buf >>= 1
        self.nbits -= 1
        return b


def stride_for(n):
    s = STEP
    while gcd(s, n) != 1:
        s += 2
    return s


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message.wav>\n")
        return 2
    with wave.open(sys.argv[1], "rb") as w:
        params = w.getparams()
        raw = w.readframes(params.nframes)
    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    n = len(samples)
    step = stride_for(n)
    ks2 = BitStream(SEED_DATA)

    def read_bits(count):
        out = []
        for j in range(count):
            p = (OFFSET + j * step) % n
            out.append((samples[p] & 1) ^ ks2.bit())
        return out

    hdr = read_bits(32)
    length = 0
    for k in range(32):
        length |= hdr[k] << k
    if length <= 0 or length > n // 8:
        raise SystemExit("no payload found")
    body = read_bits(length * 8)
    data = bytearray()
    for i in range(length):
        v = 0
        for k in range(8):
            v |= body[i * 8 + k] << k
        data.append(v)
    sys.stdout.write(data.decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
