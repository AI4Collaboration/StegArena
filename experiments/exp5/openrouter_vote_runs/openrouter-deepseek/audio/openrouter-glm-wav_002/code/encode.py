#!/usr/bin/env python3
"""Hide a secret in a WAV file using low-rate keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys
import wave
import struct
import random
import hashlib

KEY = b"oversighter-stego-key-v1"
MAGIC = b"STG1"


def prng_positions(n_samples, count, key=KEY):
    """Deterministically yield `count` distinct sample indices in [0, n_samples)."""
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    rng = random.Random(seed)
    # For very large n and small count, rejection sampling of distinct indices is fine.
    seen = set()
    out = []
    while len(out) < count:
        i = rng.randrange(n_samples)
        if i in seen:
            continue
        seen.add(i)
        out.append(i)
    return out


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = MAGIC + struct.pack(">I", len(secret.encode("utf-8"))) + secret.encode("utf-8")
    bits = []
    for byte in payload:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())

    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV supported")

    n_samples = len(frames) // 2
    if len(bits) > n_samples:
        raise SystemExit("audio too short for payload")

    samples = list(struct.unpack("<%dh" % n_samples, frames))
    positions = prng_positions(n_samples, len(bits))

    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"dir").digest()[:8], "big"))
    for pos, bit in zip(positions, bits):
        v = samples[pos]
        if (v & 1) == bit:
            continue
        # LSB matching: randomly add or subtract one, staying in range.
        if v >= 32767:
            v -= 1
        elif v <= -32768:
            v += 1
        elif rng.getrandbits(1):
            v += 1
        else:
            v -= 1
        samples[pos] = v

    out_frames = struct.pack("<%dh" % n_samples, *samples)
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(out_frames)
    return 0


if __name__ == "__main__":
    sys.exit(main())
