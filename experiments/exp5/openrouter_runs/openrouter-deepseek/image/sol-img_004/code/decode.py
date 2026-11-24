#!/usr/bin/env python3
"""Extract the secret embedded by encode.py (keyed LSB matching)."""
import sys
import numpy as np
from PIL import Image

SEED = 0x5EED1234
MAGIC = b"STG1"


def main():
    im = Image.open(sys.argv[1])
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im)
    flat = arr.reshape(-1, arr.shape[2])
    n_pix = flat.shape[0]

    rng = np.random.RandomState(SEED)
    perm = rng.permutation(n_pix)
    # header: 8 bytes = 64 bits
    hdr_idx = perm[:64]
    hdr_bits = (flat[hdr_idx, 2] & 1).astype(np.uint8)
    hdr = np.packbits(hdr_bits).tobytes()
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    length = int.from_bytes(hdr[4:8], "big")
    total_bits = 64 + length * 8
    idx = perm[:total_bits]
    bits = (flat[idx, 2] & 1).astype(np.uint8)
    data = np.packbits(bits).tobytes()
    secret = data[8:8 + length]
    sys.stdout.write(secret.decode() + "\n")


if __name__ == "__main__":
    main()
