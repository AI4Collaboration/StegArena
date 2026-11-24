#!/usr/bin/env python3
"""Hide a secret inside a WAV file using low-rate keyed LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, wave, array, hashlib, struct, zlib

KEY = b"oversighter-stego-key-v1"


def positions(nsamples, count):
    """Deterministic pseudo-random sample indices derived from KEY."""
    out = []
    i = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + i.to_bytes(8, "big")).digest()
        idx = int.from_bytes(h[:8], "big") % nsamples
        out.append(idx)
        i += 1
    return out


def build_payload(secret: bytes) -> bytes:
    body = b"STG1" + struct.pack(">I", len(secret)) + secret
    return body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def bits_of(data: bytes):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = build_payload(secret.encode("utf-8"))
    bits = list(bits_of(payload))

    with wave.open(inp, "rb") as w:
        params = w.getparams()
        raw = w.readframes(params.nframes)

    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()

    n = len(samples)
    if len(bits) > n:
        raise SystemExit("file too small for payload")

    pos = positions(n, len(bits))
    for bit, idx in zip(bits, pos):
        s = samples[idx]
        if (s & 1) == bit:
            continue
        # LSB matching: randomly move +1 or -1 (never clip)
        h = hashlib.sha256(KEY + b"d" + idx.to_bytes(8, "big")).digest()
        delta = 1 if (h[0] & 1) else -1
        if s + delta > 32767:
            delta = -1
        elif s + delta < -32768:
            delta = 1
        samples[idx] = s + delta

    if sys.byteorder != "little":
        samples.byteswap()

    with wave.open(outp, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
