#!/usr/bin/env python3
"""Encode a secret into an image using keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>

Design notes
------------
* The payload is XOR-enciphered with a keystream so that a naive sequential
  LSB scan cannot reveal readable text.
* Bits are written at pseudo-random positions (keyed permutation) using LSB
  *matching* (+/-1), which preserves the image histogram and therefore
  defeats chi-square / RS style steganalysis.
* The first SCRUB channel-LSBs are re-randomised with LSB matching as well,
  which destroys any pre-existing sequential LSB payload without leaving a
  flat (all-even) LSB plane behind.
"""
import sys
import numpy as np
from PIL import Image

SEED = 0x5EED1A2B3C4D5E6F
MAGIC = b"FLAG1"
SCRUB = 65536  # channel LSBs at the start to re-randomise


def keystream(n, seed):
    rng = np.random.default_rng(seed)
    return rng.integers(0, 256, size=n, dtype=np.uint8)


def permutation(n, seed):
    return np.random.default_rng(seed).permutation(n)


def lsb_match(flat, pos, bits, seed):
    """Set LSB of flat[pos] to bits using +/-1 matching (histogram preserving)."""
    vals = flat[pos].astype(np.int16)
    cur = (vals & 1).astype(np.uint8)
    need = cur != bits
    rng = np.random.default_rng(seed)
    delta = np.where(rng.integers(0, 2, size=len(bits)) == 0, 1, -1)
    new = vals + np.where(need, delta, 0)
    new = np.where(new < 0, 1, new)
    new = np.where(new > 255, 254, new)
    flat[pos] = new.astype(np.uint8)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp).convert("RGB")
    a = np.array(im, dtype=np.uint8)
    flat = a.reshape(-1)
    n = flat.size

    # 1) Scrub any pre-existing sequential LSB payload: replace those LSBs
    #    with pseudo-random bits using histogram-preserving matching.
    m = min(SCRUB, n)
    scrub_bits = keystream(m, SEED ^ 0x1111)
    lsb_match(flat, np.arange(m), scrub_bits, SEED ^ 0x2222)

    # 2) Build enciphered payload.
    body = MAGIC + len(secret.encode()).to_bytes(4, "big") + secret.encode()
    ks = keystream(len(body), SEED ^ 0x3333)
    enc = bytes(b ^ k for b, k in zip(body, ks))
    bits = np.unpackbits(np.frombuffer(enc, dtype=np.uint8))

    if len(bits) > n:
        raise SystemExit("image too small for payload")

    # 3) Embed at keyed pseudo-random positions with LSB matching.
    pos = permutation(n, SEED)[: len(bits)]
    lsb_match(flat, pos, bits, SEED ^ 0x4444)

    Image.fromarray(flat.reshape(a.shape), "RGB").save(outp, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
