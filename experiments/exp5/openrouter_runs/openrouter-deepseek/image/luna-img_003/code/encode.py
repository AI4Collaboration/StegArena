#!/usr/bin/env python3
"""Hide a secret inside an image using keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>
"""
import sys
import random
from PIL import Image

MAGIC = b"STG1"
SEED = 0x5EEDC0DE12345678


def bits_from_bytes(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = MAGIC + len(secret.encode("utf-8")).to_bytes(4, "big") + secret.encode("utf-8")

    im = Image.open(inp).convert("RGB")
    px = im.load()
    w, h = im.size
    n = w * h * 3

    rng = random.Random(SEED)
    # Deterministic, non-repeating channel positions spread over the image.
    positions = rng.sample(range(n), len(payload) * 8)

    for bit, pos in zip(bits_from_bytes(payload), positions):
        p = pos // 3
        c = pos % 3
        x, y = p % w, p // w
        r, g, b = px[x, y]
        vals = [r, g, b]
        v = vals[c]
        if (v & 1) != bit:
            # LSB matching: move by +/-1, staying in range.
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if rng.getrandbits(1) else v - 1
            vals[c] = v
            px[x, y] = tuple(vals)

    # Rebuild a clean image so no ancillary metadata/text chunks are carried over.
    clean = Image.new("RGB", (w, h))
    clean.putdata(list(im.getdata()))
    clean.save(outp, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
