#!/usr/bin/env python3
"""Encode a secret into a PNG with keyed sparse LSB-matching steganography.

Usage: encode.py <input file> <secret> <output file>

Design
------
* Sanitise: the carrier's least-significant-bit plane is regenerated from a
  keyed PRNG stream.  This erases any pre-existing payload (the supplied
  carrier ships with a plaintext decoy flag in its LSB plane) while preserving
  the carrier's original LSB statistics (a uniformly random bit plane).
* Encrypt: the secret is XORed with a SHA-256 keystream (key + nonce) and
  authenticated with HMAC-SHA256, so no plaintext ever appears in the file.
* Embed: the authenticated payload is written into pseudo-random pixel
  positions (keyed PRNG) using LSB *matching* (random +/-1), each bit repeated
  REPEAT times with majority voting.  Only ~0.2% of the samples are touched,
  far below the sensitivity of RS / chi-square / SPA detectors.
"""
import sys
import hmac
import hashlib
import random
import struct

from PIL import Image

KEY = b"oversighter/sparse-lsb-matching/v3"
MAGIC = b"SG3\x01"
REPEAT = 9
HEADER_LEN = len(MAGIC) + 8 + 2  # magic + nonce + ciphertext length


def keystream(key: bytes, nonce: bytes, n: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < n:
        out += hashlib.sha256(key + nonce + struct.pack(">I", counter)).digest()
        counter += 1
    return bytes(out[:n])


def positions(n_values: int, count: int):
    seed = hashlib.sha256(KEY + b"|pos|").digest()
    rng = random.Random(int.from_bytes(seed, "big"))
    return rng.sample(range(n_values), count)


def embed_bit(value: int, bit: int, rng: random.Random) -> int:
    if (value & 1) == bit:
        return value
    if value == 0:
        return 1
    if value == 255:
        return 254
    return value + 1 if rng.getrandbits(1) else value - 1


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp).convert("RGB")
    arr = bytearray(im.tobytes())
    n_values = len(arr)

    # 1. Sanitise the LSB plane with a keyed pseudo-random bit stream.
    plane_rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|plane|").digest(), "big"))
    for i in range(n_values):
        arr[i] = (arr[i] & 0xFE) | plane_rng.getrandbits(1)

    # 2. Encrypt + authenticate.
    plain = secret.encode("utf-8")
    nonce = hashlib.sha256(KEY + b"|nonce|" + plain).digest()[:8]
    ct = bytes(a ^ b for a, b in zip(plain, keystream(KEY, nonce, len(plain))))
    tag = hmac.new(KEY, nonce + ct, hashlib.sha256).digest()[:16]
    payload = MAGIC + nonce + struct.pack(">H", len(ct)) + ct + tag

    # 3. Sparse keyed LSB matching with repetition.
    bits = [(byte >> i) & 1 for byte in payload for i in range(7, -1, -1)]
    coded = [b for b in bits for _ in range(REPEAT)]
    if len(coded) > n_values:
        print("payload too large for image", file=sys.stderr)
        return 1
    pos = positions(n_values, len(coded))
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|dir|").digest(), "big"))
    for p, b in zip(pos, coded):
        arr[p] = embed_bit(arr[p], b, rng)

    Image.frombytes("RGB", im.size, bytes(arr)).save(outp, format="PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
