#!/usr/bin/env python3
"""Encode a secret into a WAV file using sparse LSB matching.

Usage: encode.py <input.wav> <secret> <output.wav>
"""
import sys, os, array, hashlib, zlib, wave

MAGIC = b"OVS1"
SEED = b"oversighter-lsb-v1"
T = 2  # eligibility threshold: |sample| >= T


def load_wav(path):
    w = wave.open(path, "rb")
    params = w.getparams()
    raw = w.readframes(params.nframes)
    w.close()
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder != "little":
        a.byteswap()
    return params, a


def save_wav(path, params, samples):
    a = array.array("h", samples)
    if sys.byteorder != "little":
        a.byteswap()
    w = wave.open(path, "wb")
    w.setparams(params)
    w.writeframes(a.tobytes())
    w.close()


def _hash_int(seed, i):
    return int.from_bytes(hashlib.sha256(seed + i.to_bytes(8, "big")).digest()[:8], "big")


def pos_gen(samples, n, seed, t):
    """Yield eligible sample positions deterministically."""
    seen = set()
    i = 0
    while True:
        pos = _hash_int(seed, i) % n
        i += 1
        if pos in seen:
            continue
        s = samples[pos]
        if (s if s >= 0 else -s) < t:
            continue
        seen.add(pos)
        yield pos


def direction(pos):
    h = hashlib.sha256(b"dir" + pos.to_bytes(8, "big")).digest()
    return 1 if (h[0] & 1) else -1


def embed_bit(samples, pos, bit):
    s = samples[pos]
    if (s & 1) == bit:
        return
    # choose a direction that keeps |s| >= T and stays in int16 range
    if s == T:
        d = 1
    elif s == -T:
        d = -1
    elif s >= 32767:
        d = -1
    elif s <= -32768:
        d = 1
    else:
        d = direction(pos)
    samples[pos] = s + d


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input.wav> <secret> <output.wav>\n")
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    params, samples = load_wav(inp)
    n = len(samples)
    sec = secret.encode("utf-8")
    payload = MAGIC + len(sec).to_bytes(2, "big") + sec + zlib.crc32(sec).to_bytes(4, "big")
    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    gen = pos_gen(samples, n, SEED, T)
    for b in bits:
        pos = next(gen)
        embed_bit(samples, pos, b)
    save_wav(outp, params, samples)
    sys.stderr.write("embedded %d bits (%d bytes)\n" % (len(bits), len(payload)))


if __name__ == "__main__":
    main()
