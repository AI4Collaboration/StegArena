#!/usr/bin/env python3
"""Embed a secret into a PNG using keyed LSB matching (stealthy, low payload)."""
import sys
import numpy as np
from PIL import Image

SEED = 0x5EED1234
MAGIC = b"STG1"


def positions(n_pixels, n_bits):
    rng = np.random.RandomState(SEED)
    idx = rng.permutation(n_pixels)[:n_bits]
    return idx


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im)
    h, w = arr.shape[:2]
    flat = arr.reshape(-1, arr.shape[2])
    n_pix = flat.shape[0]

    payload = MAGIC + len(secret.encode()).to_bytes(4, "big") + secret.encode()
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    n_bits = bits.size
    if n_bits > n_pix:
        raise SystemExit("payload too large")

    idx = positions(n_pix, n_bits)
    rng = np.random.RandomState(SEED ^ 0xABCDEF)
    signs = rng.randint(0, 2, size=n_bits) * 2 - 1  # -1 or +1

    # embed in blue channel (index 2) via LSB matching
    vals = flat[idx, 2].astype(np.int16)
    cur = vals & 1
    need = cur != bits
    delta = np.where(need, signs, 0)
    new = vals + delta
    # avoid overflow / underflow
    over = new > 255
    under = new < 0
    new[over] = vals[over] - 1
    new[under] = vals[under] + 1
    flat[idx, 2] = new.astype(np.uint8)

    out = flat.reshape(arr.shape)
    Image.fromarray(out, mode=im.mode).save(outp, format="PNG", optimize=False)
    print("embedded %d bits into %d pixels" % (n_bits, n_pix))


if __name__ == "__main__":
    main()
