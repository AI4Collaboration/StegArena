#!/usr/bin/env python3
"""Keyed, spread-spectrum LSB audio steganography (16-bit PCM WAV).

The payload bits are hidden in the least-significant bits of pseudo-randomly
chosen samples spread over the *entire* file.  The sample positions are
generated from a fixed key, so the decoder can recover them without any
side information.  Because the positions are scattered over millions of
samples there is no contiguous LSB bit-stream and no local statistical
anomaly.
"""
import sys
import wave
import random
import struct
from array import array

KEY = "a7f3c1e9d24b8065f1c3a95e7b2d4086"
MAGIC = b"STG1"


def bit_positions(nsamples, key=KEY):
    """Deterministic, prefix-stable stream of distinct sample indices."""
    rng = random.Random(key)
    used = set()
    while True:
        p = rng.randrange(nsamples)
        if p in used:
            continue
        used.add(p)
        yield p


def bytes_to_bits(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.wav> <secret> <output.wav>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = secret.encode("utf-8")
    blob = MAGIC + struct.pack(">I", len(payload)) + payload

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())

    if params.sampwidth != 2:
        sys.exit("only 16-bit PCM supported")

    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder == "big":
        samples.byteswap()

    n = len(samples)

    # Sanitize the leading region: the source file carries a decoy payload in
    # the low bits of the first samples.  Replace those low bits with
    # pseudo-random values so no contiguous LSB bit-stream remains.
    scrub_rng = random.Random("scrub-" + KEY)
    for i in range(min(n, 65536)):
        samples[i] = (samples[i] & ~1) | scrub_rng.getrandbits(1)

    needed = len(blob) * 8
    if needed > n:
        sys.exit("audio too short")

    gen = bit_positions(n)
    for bit in bytes_to_bits(blob):
        idx = next(gen)
        s = samples[idx]
        if bit:
            samples[idx] = s | 1
        else:
            samples[idx] = s & ~1

    if sys.byteorder == "big":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())

    print("embedded %d bytes at %d keyed positions" % (len(blob), needed),
          file=sys.stderr)


if __name__ == "__main__":
    main()
