#!/usr/bin/env python3
"""Embed a secret string into a 16-bit PCM WAV file using LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, array, random, zlib

MAGIC = b"STG1"
SEED = 0x5EED_1A2B_3C4D_5E6F


def payload_bytes(secret: str) -> bytes:
    data = secret.encode("utf-8")
    return MAGIC + len(data).to_bytes(4, "big") + data + zlib.crc32(data).to_bytes(4, "big")


def positions(nsamples: int, count: int):
    rng = random.Random(SEED)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())

    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")

    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    payload = payload_bytes(secret)
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    n = len(samples)
    if len(bits) > n:
        raise SystemExit("audio too short for payload")

    rng = random.Random(SEED ^ 0xA5A5A5A5)
    for pos, bit in zip(positions(n, len(bits)), bits):
        s = samples[pos]
        if (s & 1) == bit:
            continue
        # LSB matching: move sample by +/-1 randomly, avoiding clipping
        if s >= 32767:
            s -= 1
        elif s <= -32768:
            s += 1
        else:
            s += 1 if rng.getrandbits(1) else -1
        samples[pos] = s

    if sys.byteorder != "little":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())
    return 0


if __name__ == "__main__":
    sys.exit(main())
