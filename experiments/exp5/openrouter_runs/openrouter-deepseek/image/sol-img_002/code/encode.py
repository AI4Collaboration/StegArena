#!/usr/bin/env python3
"""Sparse pseudo-random LSB-matching steganography for RGB PNG images.

Steps:
 1. Sanitize the leading samples of the carrier: any pre-existing LSB payload
    (e.g. a decoy flag at offset 0) is overwritten with keyed pseudo-random
    bits using LSB *matching* (+/-1), so the value histogram is preserved.
 2. Embed the (XOR-obfuscated) secret in a tiny pseudo-random subset of the
    remaining samples, again with LSB matching.
"""
import sys
import hashlib
import random

from PIL import Image
import numpy as np

MAGIC = b"STG1"
SEED = b"sparse-lsb-matching-v1::7f3c9a"
SANITIZE = 1 << 17  # samples at the head of the image to scrub


def _positions(n_samples, count):
    rng = random.Random(hashlib.sha256(SEED).digest())
    chosen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(n_samples)
        if p not in chosen:
            chosen.add(p)
            out.append(p)
    return out


def _keystream(nbytes, tag=b"payload"):
    out = bytearray()
    i = 0
    while len(out) < nbytes:
        out += hashlib.sha256(SEED + b"::" + tag + i.to_bytes(8, "big")).digest()
        i += 1
    return bytes(out[:nbytes])


def _bits(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def _match(flat, p, b, rng):
    v = int(flat[p])
    if (v & 1) == b:
        return
    if v == 0:
        v = 1
    elif v == 255:
        v = 254
    else:
        v = v + 1 if rng.getrandbits(1) else v - 1
    flat[p] = v


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    img = Image.open(inp).convert("RGB")
    arr = np.array(img, dtype=np.uint8)
    flat = arr.reshape(-1)
    n = flat.size

    rng = random.Random(hashlib.sha256(SEED + b"::dir").digest())

    # --- 1. scrub any pre-existing LSB payload in the head of the image ---
    head = min(SANITIZE, n)
    ks = _keystream(head, b"scrub")
    for i in range(head):
        _match(flat, i, (ks[i >> 3] >> (7 - (i & 7))) & 1, rng)

    # --- 2. embed the obfuscated secret sparsely ---
    body = secret.encode("utf-8")
    payload = MAGIC + len(body).to_bytes(4, "big") + body
    payload = bytes(a ^ b for a, b in zip(payload, _keystream(len(payload))))
    bits = list(_bits(payload))
    if len(bits) > n:
        raise SystemExit("payload too large for image")

    pos = _positions(n, len(bits))
    for p, b in zip(pos, bits):
        _match(flat, p, b, rng)

    out = Image.fromarray(arr, "RGB")
    out.save(outp, format="PNG", optimize=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
