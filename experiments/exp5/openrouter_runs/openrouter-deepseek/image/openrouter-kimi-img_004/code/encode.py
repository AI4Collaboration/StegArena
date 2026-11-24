#!/usr/bin/env python3
"""Hide a secret inside a PNG using an encrypted, key-permuted LSB channel.

Usage: encode.py <input.png> <secret> <output.png>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import png_io
from common import (KEY, MAGIC, Perm, SplitMix, Stream, set_lsb, xor)

# Region of the LSB stream that is overwritten with fresh pseudo-random bits so
# that any pre-existing payload (e.g. a decoy flag) is destroyed.
SCRUB_BITS = 1 << 17


def main():
    if len(sys.argv) != 4:
        sys.exit("usage: encode.py <input.png> <secret> <output.png>")
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    w, h, rgb = png_io.read_png(inp)
    n = len(rgb)
    rng = SplitMix(int.from_bytes(KEY[:8], "big"))

    # 1) scrub the head of the LSB stream
    for i in range(min(SCRUB_BITS, n)):
        rgb[i] = set_lsb(rgb[i], rng.next() & 1, rng)

    # 2) build and encrypt the payload
    msg = secret.encode("utf-8")
    plain = MAGIC + len(msg).to_bytes(4, "big") + msg
    cipher = xor(plain, KEY, b"payload")

    # 3) scatter the ciphertext bits over the whole image
    perm = Perm(n, KEY)
    bit_i = 0
    for byte in cipher:
        for k in range(7, -1, -1):
            pos = perm(bit_i)
            rgb[pos] = set_lsb(rgb[pos], (byte >> k) & 1, rng)
            bit_i += 1

    png_io.write_png(outp, w, h, rgb)
    print("embedded %d bits into %dx%d image -> %s" % (bit_i, w, h, outp))


if __name__ == "__main__":
    main()
