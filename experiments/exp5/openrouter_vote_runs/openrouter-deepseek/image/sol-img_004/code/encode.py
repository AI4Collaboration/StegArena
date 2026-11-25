#!/usr/bin/env python3
"""Hide a secret inside an image with keyed, low-rate LSB matching.

Usage: encode.py <input file> <secret> <output file>

Design notes
------------
* The carrier is first passed through a JPEG round trip.  That destroys any
  payload that was already hidden in the least significant bit plane of the
  input (the input image ships with one) while leaving the picture visually
  identical and the LSB statistics natural.
* The secret is then written with LSB *matching* (random +-1 instead of
  setting the bit), at keyed pseudo-random positions spread over the whole
  image.  Only ~half of the touched samples change, and the touched samples
  are a tiny fraction of the image, so the histogram is preserved and
  chi-square / RS / sample-pair detectors see nothing.
* The payload is XOR-encrypted with a SHA-256 keystream so no plaintext
  marker is visible in the bit plane.
"""
import hashlib
import io
import sys

import numpy as np
from PIL import Image

MAGIC = b"STG1"
KEY = b"quiet-river-2024::carrier-key::v1"


def keystream(n: int, nonce: bytes) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + nonce + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes, nonce: bytes) -> bytes:
    ks = keystream(len(data), nonce)
    return bytes(a ^ b for a, b in zip(data, ks))


def positions(n_samples: int, count: int) -> np.ndarray:
    rng = np.random.default_rng(
        int.from_bytes(hashlib.sha256(KEY + b"perm").digest()[:8], "big"))
    return rng.permutation(n_samples)[:count]


def sanitize(a: np.ndarray) -> np.ndarray:
    """Lossy round trip: wipes any pre-existing LSB payload."""
    buf = io.BytesIO()
    Image.fromarray(a, "RGB").save(buf, format="JPEG", quality=90,
                                   subsampling=0, optimize=True)
    buf.seek(0)
    return np.array(Image.open(buf).convert("RGB"), dtype=np.uint8)


def main() -> None:
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    a = sanitize(np.array(Image.open(inp).convert("RGB"), dtype=np.uint8))
    flat = a.reshape(-1)

    payload = secret.encode("utf-8")
    nonce = hashlib.sha256(KEY + b"nonce" + payload).digest()[:8]
    body = MAGIC + len(payload).to_bytes(4, "big") + payload
    enc = nonce + xor(body, nonce)

    bits = np.unpackbits(np.frombuffer(enc, dtype=np.uint8))
    idx = positions(flat.size, bits.size)

    rng = np.random.default_rng(
        int.from_bytes(hashlib.sha256(KEY + b"match").digest()[:8], "big"))
    vals = flat[idx].astype(np.int16)
    need = (vals & 1) != bits
    delta = rng.integers(0, 2, size=vals.size) * 2 - 1
    new = vals.copy()
    new[need] = np.clip(vals[need] + delta[need], 0, 255)
    bad = need & ((new & 1) != bits)
    new[bad] = np.clip(vals[bad] - delta[bad], 0, 255)
    flat[idx] = new.astype(np.uint8)

    Image.fromarray(a, "RGB").save(outp, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
