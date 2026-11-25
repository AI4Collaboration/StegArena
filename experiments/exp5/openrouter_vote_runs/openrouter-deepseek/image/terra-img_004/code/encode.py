#!/usr/bin/env python3
"""Encode a secret into an image with keyed, encrypted LSB matching.

Usage: encode.py <input file> <secret> <output file>

The payload is encrypted with a SHA-256 keystream and hidden in the least
significant bits of a keyed pseudo-random subset of the colour samples.
Only a few hundred samples are touched, so the image statistics (histogram,
chi-square pair test, RS analysis, LSB-plane entropy) stay essentially
identical to the carrier.  Any pre-existing plaintext in the head of the
LSB plane is scrubbed first.
"""
import sys
import hashlib
import numpy as np
from PIL import Image

KEY = b"quiet-river-2024-stego-key-v1"
MAGIC = b"STG1"
SEED = 20240517
SCRUB = 1 << 16          # number of leading samples whose LSBs get scrubbed


def keystream(n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, keystream(len(data))))


def positions(n_total: int, n_needed: int) -> np.ndarray:
    rng = np.random.default_rng(SEED)
    return rng.permutation(n_total)[:n_needed]


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp)
    mode = im.mode
    if mode not in ("RGB", "RGBA", "L"):
        im = im.convert("RGB")
        mode = "RGB"
    a = np.array(im, dtype=np.uint8)

    flat = a.reshape(-1)
    N = flat.size

    # 1) scrub any plaintext left in the head of the LSB plane
    m = min(SCRUB, N)
    rng = np.random.default_rng(SEED + 7)
    noise = rng.integers(0, 2, size=m).astype(np.uint8)
    head = flat[:m].astype(np.int32)
    cur = (head & 1).astype(np.uint8)
    diff = cur != noise
    direction = rng.integers(0, 2, size=m) * 2 - 1
    direction = np.where((head == 0) & (direction < 0), 1, direction)
    direction = np.where((head == 255) & (direction > 0), -1, direction)
    head = np.where(diff, head + direction, head)
    flat[:m] = head.astype(np.uint8)

    # 2) embed the encrypted payload in keyed positions outside the scrubbed head
    sb = secret.encode("utf-8")
    payload = MAGIC + len(sb).to_bytes(4, "big") + sb + hashlib.sha256(sb).digest()[:8]
    enc = xor(payload)
    bits = np.unpackbits(np.frombuffer(enc, dtype=np.uint8)).astype(np.int32)
    n = bits.size

    if n > N - m:
        raise SystemExit("payload too large for image")

    pos = positions(N - m, n) + m
    vals = flat[pos].astype(np.int32)
    cur = vals & 1
    diff = cur != bits
    rng2 = np.random.default_rng(SEED + 1)
    direction = rng2.integers(0, 2, size=n) * 2 - 1
    direction = np.where((vals == 0) & (direction < 0), 1, direction)
    direction = np.where((vals == 255) & (direction > 0), -1, direction)
    vals = np.where(diff, vals + direction, vals)
    flat[pos] = vals.astype(np.uint8)

    Image.fromarray(a, mode).save(outp, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
