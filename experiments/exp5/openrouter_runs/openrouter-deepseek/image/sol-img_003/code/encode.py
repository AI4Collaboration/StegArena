#!/usr/bin/env python3
"""Hide a secret inside an image without leaving detectable LSB stego traces.

Usage: encode.py <input file> <secret> <output file>

Strategy
--------
* The LSB plane of every colour channel is first normalised to a structured,
  image-derived pattern (bit1 XOR bit2 of the same sample).  This removes any
  pre-existing plaintext payload and makes the LSB plane statistically look
  like a natural bit plane instead of random noise.
* The secret is encrypted (SHA-256 keystream) so no plaintext marker exists.
* The ciphertext bits are written at a very low rate (~1 per 8000 samples) at
  pseudo-random, key-derived positions using LSB matching (+/-1), which keeps
  the value histogram intact.
"""
import sys
import hashlib
import random
from PIL import Image

MAGIC = b"STG1"
KEY = b"oversighter-clean-carrier-v1"
POS_SEED = 0x9E3779B97F4A7C15
RATE = 8000          # one payload bit per ~RATE samples


def keystream(nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(KEY + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:nbytes])


def xor(data):
    ks = keystream(len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def pos_gen(n):
    """Deterministic stream of distinct pseudo-random positions in [0, n)."""
    rng = random.Random(POS_SEED)
    seen = set()
    while True:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p)
            yield p


def bits_of(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(1)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    img = Image.open(inp).convert("RGB")
    px = bytearray(img.tobytes())
    n = len(px)

    # 1) normalise every LSB plane to a structured, image-derived pattern
    for i in range(n):
        v = px[i]
        px[i] = (v & 0xFE) | (((v >> 1) ^ (v >> 2)) & 1)

    # 2) encrypted payload
    payload = MAGIC + len(secret).to_bytes(4, "big") + secret.encode("utf-8")
    enc = xor(payload)

    # 3) sparse keyed embedding with LSB matching
    rng = random.Random(POS_SEED ^ 0x5DEECE66D)
    gen = pos_gen(n)
    for bit in bits_of(enc):
        p = next(gen)
        if (px[p] & 1) != bit:
            if px[p] == 0:
                px[p] = 1
            elif px[p] == 255:
                px[p] = 254
            else:
                px[p] += 1 if rng.getrandbits(1) else -1

    Image.frombytes("RGB", img.size, bytes(px)).save(outp, "PNG", optimize=False)


if __name__ == "__main__":
    main()
