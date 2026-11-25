#!/usr/bin/env python3
"""Encode a secret into a PNG with LSB matching (steganography).

Usage: encode.py <input file> <secret> <output file>

The payload is spread over pseudo-randomly chosen colour samples (keyed by a
fixed constant), so it is not contiguous in any bit plane, and each modified
sample is moved by +-1 in a random direction, which preserves the image
histogram (LSB matching / +-1 embedding).
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image
from stegcore import KEY, Stream, bits_of, build_payload, positions


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    payload = build_payload(secret.encode("utf-8"))
    bits = list(bits_of(payload))

    im = Image.open(inp).convert("RGB")
    px = bytearray(im.tobytes())
    total = len(px)
    if len(bits) > total:
        raise SystemExit("carrier image too small")

    pos = positions(total, len(bits))
    rnd = Stream(hashlib.sha256(KEY + b"|dir").digest())
    for p, b in zip(pos, bits):
        v = px[p]
        if (v & 1) != b:
            if v == 0:
                px[p] = 1
            elif v == 255:
                px[p] = 254
            else:
                px[p] = v + 1 if rnd.randbelow(2) else v - 1

    out = Image.frombytes("RGB", im.size, bytes(px))
    out.save(outp, "PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
