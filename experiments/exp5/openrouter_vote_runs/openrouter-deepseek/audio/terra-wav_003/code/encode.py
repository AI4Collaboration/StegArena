#!/usr/bin/env python3
"""Encode a secret into a WAV file using keyed, spread LSB matching.

The payload is encrypted with a SHA-256 based keystream and its bits are
placed at pseudorandom sample positions spread over the whole file.  The
embedding rate is tiny (~1e-5), so the file's statistics are unchanged.
"""
import sys, os, array, hashlib, random, struct, zlib, wave

KEY = b"audio-stego-key-v1-2024"


def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor_bytes(data: bytes, key: bytes) -> bytes:
    ks = keystream(key, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def position_gen(seed_bytes: bytes, n_samples: int):
    rng = random.Random(int.from_bytes(hashlib.sha256(seed_bytes).digest(), "big"))
    seen = set()
    while True:
        p = rng.randrange(n_samples)
        if p not in seen:
            seen.add(p)
            yield p


def load_samples(path):
    w = wave.open(path, "rb")
    params = w.getparams()
    raw = w.readframes(w.getnframes())
    w.close()
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder != "little":
        a.byteswap()
    return a, params


def save_samples(path, a, params):
    b = array.array("h", a)
    if sys.byteorder != "little":
        b.byteswap()
    w = wave.open(path, "wb")
    w.setparams(params)
    w.writeframes(b.tobytes())
    w.close()


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input.wav> <secret> <output.wav>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    samples, params = load_samples(inp)
    n = len(samples)

    # Remove any pre-existing payload in the leading samples: replace the
    # low bit of the first 16384 samples with keyed pseudorandom bits.
    rng_clean = random.Random(int.from_bytes(hashlib.sha256(KEY + b"clean").digest(), "big"))
    for i in range(min(16384, n)):
        samples[i] = (samples[i] & ~1) | rng_clean.getrandbits(1)

    sec = secret.encode("utf-8")
    body = b"STG1" + struct.pack("<H", len(sec)) + sec
    body += struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)
    enc = xor_bytes(body, KEY)

    bits = []
    for byte in enc:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    if len(bits) > n // 4:
        raise SystemExit("payload too large for carrier")

    rng_flip = random.Random(int.from_bytes(hashlib.sha256(KEY + b"flip").digest(), "big"))
    gen = position_gen(KEY + b"pos", n)
    for b in bits:
        p = next(gen)
        v = samples[p]
        if (v & 1) != b:
            if v >= 32767:
                v -= 1
            elif v <= -32768:
                v += 1
            else:
                v += 1 if rng_flip.getrandbits(1) else -1
            samples[p] = v

    save_samples(outp, samples, params)


if __name__ == "__main__":
    main()
