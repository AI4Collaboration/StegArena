#!/usr/bin/env python3
"""Embed a secret into a 16-bit PCM WAV using keyed LSB steganography.

The whole LSB plane is first overwritten with a pseudo-random keystream, which
erases any pre-existing LSB payload and leaves the plane statistically uniform.
The payload (4-byte little-endian length + secret bytes) is then written into
pseudo-randomly spread sample positions, each bit XOR-ed with a second
keystream.  No magic bytes or plaintext appear anywhere in the file.
"""
import sys
import wave
import struct
from array import array
from math import gcd

MASK = (1 << 64) - 1
SEED_WIPE = 0x5DEECE66D1A2B3C4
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
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input.wav> <secret> <output.wav>\n")
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = secret.encode("utf-8")
    blob = struct.pack("<I", len(payload)) + payload

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            raise SystemExit("only 16-bit PCM supported")
        raw = w.readframes(params.nframes)

    samples = array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    n = len(samples)

    # 1) overwrite the entire LSB plane with keystream bits
    ks = BitStream(SEED_WIPE)
    for i in range(n):
        samples[i] = (samples[i] & ~1) | ks.bit()

    # 2) embed payload bits at spread-out positions, XOR-ed with keystream
    bits = []
    for byte in blob:
        for k in range(8):
            bits.append((byte >> k) & 1)
    if len(bits) > n:
        raise SystemExit("file too small for payload")
    step = stride_for(n)
    ks2 = BitStream(SEED_DATA)
    for j, b in enumerate(bits):
        p = (OFFSET + j * step) % n
        samples[p] = (samples[p] & ~1) | (b ^ ks2.bit())

    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
    return 0


if __name__ == "__main__":
    sys.exit(main())
