#!/usr/bin/env python3
"""Hide a secret inside a 16-bit PCM WAV using keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, struct, zlib, random
from array import array

KEY = 0x51E9A7C3D2B48F61
MAGIC = b"STG1"


def positions(nsamples, count):
    rng = random.Random(KEY)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.getrandbits(64) % nsamples
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = MAGIC + struct.pack("<I", len(secret.encode())) + secret.encode()
    payload += struct.pack("<I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")
    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)
    if len(bits) > n:
        raise SystemExit("file too small")

    rng = random.Random(KEY ^ 0x9E3779B97F4A7C15)
    for p, b in zip(positions(n, len(bits)), bits):
        cur = samples[p]
        if (cur & 1) == b:
            continue
        delta = 1 if rng.getrandbits(1) else -1
        nv = cur + delta
        if nv > 32767 or nv < -32768:
            nv = cur - delta
        samples[p] = nv

    if sys.byteorder != "little":
        samples.byteswap()
    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
