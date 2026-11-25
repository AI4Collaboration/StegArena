#!/usr/bin/env python3
"""Sparse LSB steganography for 16-bit PCM WAV files.

The secret is spread across a small, pseudorandomly chosen subset of the
audio samples (one bit per chosen sample).  Because only a few hundred
samples out of millions are touched, the modification is statistically
and perceptually invisible.
"""
import sys, wave, array, random, struct

SEED = 0x5EEDBEEF
MAGIC = b"STG1"


def position_stream(n, rng):
    """Yield distinct sample indices in a deterministic pseudorandom order."""
    seen = set()
    while True:
        p = rng.randrange(n)
        if p in seen:
            continue
        seen.add(p)
        yield p


def bits_from_bytes(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())

    if params.sampwidth != 2:
        sys.exit("only 16-bit PCM supported")

    samples = array.array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    payload = MAGIC + struct.pack("<I", len(secret.encode())) + secret.encode()
    bits = list(bits_from_bytes(payload))

    n = len(samples)
    if len(bits) > n:
        sys.exit("audio too short")

    rng = random.Random(SEED)
    stream = position_stream(n, rng)
    for bit in bits:
        pos = next(stream)
        v = samples[pos]
        if (v & 1) != bit:
            if v == 32767:
                v -= 1
            elif v == -32768:
                v += 1
            else:
                v += 1 if (v & 1) == 0 else -1
            samples[pos] = v

    if sys.byteorder == "big":
        samples.byteswap()

    with wave.open(out, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
