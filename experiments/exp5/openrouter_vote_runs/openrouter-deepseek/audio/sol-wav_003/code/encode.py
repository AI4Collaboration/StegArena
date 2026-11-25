#!/usr/bin/env python3
"""Hide a secret in a WAV file with keyed LSB matching.

LSB matching (+/-1) is used instead of LSB replacement so that the
sample histogram and pair-of-values statistics are preserved, which
defeats chi-square / RS style steganalysis.  The payload bits are
scattered over the whole file at pseudorandom positions derived from a
key.  All auxiliary metadata chunks are dropped so the output looks like
a plain PCM recording.
"""
import sys
import wave
import array
import random
import struct

MAGIC = b"STG1"
PAYLOAD_BYTES = 128          # fixed payload size (secret is zero padded)
SEED = 0x9E3779B97F4A7C15     # key shared with the decoder


def positions(n, k):
    rng = random.Random(SEED)
    return rng.sample(range(n), k)


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())

    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    sec = secret.encode("utf-8")
    if len(sec) + 6 > PAYLOAD_BYTES:
        sys.exit("secret too long")
    payload = MAGIC + struct.pack("<H", len(sec)) + sec
    payload += b"\x00" * (PAYLOAD_BYTES - len(payload))

    bits = []
    for byte in payload:
        for i in range(8):
            bits.append((byte >> i) & 1)

    n = len(samples)
    if n < len(bits):
        sys.exit("audio too short")
    pos = positions(n, len(bits))
    rng = random.Random(SEED ^ 0xA5A5A5A5)
    for p, bit in zip(pos, bits):
        v = samples[p]
        if (v & 1) != bit:
            # LSB matching: move by +/-1 in a random direction, staying
            # inside the signed 16-bit range.
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if rng.getrandbits(1) else -1
            samples[p] = v

    if sys.byteorder != "little":
        samples.byteswap()

    with wave.open(outp, "wb") as out:
        out.setparams(params)
        out.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
