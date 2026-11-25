#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys
import wave
import struct
import random
import hashlib

KEY = b"oversighter-stego-key-v1"
MAGIC = b"STG1"


def prng_positions(n_samples, count, key=KEY):
    seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    rng = random.Random(seed)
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
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with wave.open(sys.argv[1], "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM WAV supported")
    n_samples = len(frames) // 2
    samples = struct.unpack("<%dh" % n_samples, frames)

    # Read enough bits for magic + 32-bit length, then the body.
    header_bits = (len(MAGIC) + 4) * 8
    positions = prng_positions(n_samples, header_bits)
    header = bytearray()
    acc = 0
    for k, pos in enumerate(positions):
        acc = (acc << 1) | (samples[pos] & 1)
        if (k + 1) % 8 == 0:
            header.append(acc)
            acc = 0
    if bytes(header[:4]) != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack(">I", bytes(header[4:8]))[0]
    total_bits = header_bits + length * 8
    positions = prng_positions(n_samples, total_bits)
    data = bytearray()
    acc = 0
    for k, pos in enumerate(positions):
        acc = (acc << 1) | (samples[pos] & 1)
        if (k + 1) % 8 == 0:
            data.append(acc)
            acc = 0
    secret = bytes(data[len(MAGIC) + 4:]).decode("utf-8")
    print(secret)
    return 0


if __name__ == "__main__":
    sys.exit(main())
