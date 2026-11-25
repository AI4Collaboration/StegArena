#!/usr/bin/env python3
"""Sparse LSB-matching audio steganography encoder.

Usage: encode.py <input.wav> <secret> <output.wav>

The secret is stored as: magic(4) | length(4, big endian) | payload | crc32(4)
Each bit is written into the least significant bit of a pseudo-randomly chosen
16-bit PCM sample using *LSB matching* (the sample is nudged by +/-1 only when
its LSB differs from the desired bit).  This preserves the sample histogram and
is statistically far harder to detect than plain LSB replacement.  Every bit is
repeated REP times at independent positions and recovered by majority vote.
"""
import sys, wave, random, zlib, struct

MAGIC = b"STG1"
SEED = 0x5EED1234
REP = 7          # repetitions per bit (majority vote)
SPREAD = 1       # positions drawn from the whole sample stream


def positions(n_samples, n_bits):
    rng = random.Random(SEED)
    return rng.sample(range(n_samples), n_bits * REP)


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input.wav> <secret> <output.wav>\n")
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = secret.encode("utf-8")
    blob = MAGIC + struct.pack(">I", len(payload)) + payload
    blob += struct.pack(">I", zlib.crc32(blob) & 0xFFFFFFFF)

    bits = []
    for byte in blob:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = bytearray(w.readframes(w.getnframes()))

    n_samples = len(raw) // 2
    pos = positions(n_samples, len(bits))

    rng = random.Random(SEED ^ 0xA5A5A5A5)
    for bi, bit in enumerate(bits):
        for r in range(REP):
            idx = pos[bi * REP + r]
            off = idx * 2
            val = raw[off] | (raw[off + 1] << 8)
            if val >= 0x8000:
                val -= 0x10000
            if (val & 1) != bit:
                # LSB matching: nudge by +/-1, respecting int16 range
                if val >= 32767:
                    val -= 1
                elif val <= -32768:
                    val += 1
                else:
                    val += 1 if rng.getrandbits(1) else -1
                u = val & 0xFFFF
                raw[off] = u & 0xFF
                raw[off + 1] = (u >> 8) & 0xFF

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(bytes(raw))

    sys.stderr.write("encoded %d bytes (%d bits x %d) into %d samples\n"
                     % (len(blob), len(bits), REP, n_samples))


if __name__ == "__main__":
    main()
