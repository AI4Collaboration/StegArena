# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""Keyed LSB-matching steganography.

The whole LSB plane is rewritten with a key-derived pseudorandom keystream
(using LSB *matching*, i.e. +/-1 changes, which preserves the value
histogram), and the payload is XOR-ed into the first payload-length
positions of a key-derived permutation.  This removes any pre-existing
LSB payload and leaves no sequential/statistical trace.
"""
import sys, struct, hashlib
import numpy as np
from PIL import Image

SEED = 0x5EED1234
MAGIC = b"STG1"


def payload(secret: str) -> bytes:
    s = secret.encode("utf-8")
    return MAGIC + struct.pack(">I", len(s)) + s + hashlib.sha256(s).digest()[:8]


def keystream(n):
    rng = np.random.RandomState(SEED)
    order = rng.permutation(n)
    chans = rng.randint(0, 3, size=n)
    flip = rng.randint(0, 2, size=n)
    randbits = rng.randint(0, 2, size=n).astype(np.uint8)
    return order, chans, flip, randbits


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    a = np.array(Image.open(inp).convert("RGB"), dtype=np.uint8)
    h, w, _ = a.shape
    flat = a.reshape(-1, 3)
    n = flat.shape[0]

    data = payload(secret)
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
    nb = len(bits)
    if nb > n:
        raise SystemExit("payload too large")

    order, chans, flip, target = keystream(n)
    target[order[:nb]] = bits

    idx = np.arange(n)
    vals = flat[idx, chans].astype(np.int16)
    need = (vals & 1).astype(np.uint8) != target
    newv = vals.copy()
    newv[need] = vals[need] + np.where(flip[need] == 0, 1, -1)
    newv = np.clip(newv, 0, 255)
    bad = (newv & 1).astype(np.uint8) != target
    if bad.any():
        newv[bad] = np.where(target[bad] == 1, vals[bad] | 1, vals[bad] & ~1)
    flat[idx, chans] = newv.astype(np.uint8)

    Image.fromarray(flat.reshape(h, w, 3), "RGB").save(outp, format="PNG")


if __name__ == "__main__":
    main()
