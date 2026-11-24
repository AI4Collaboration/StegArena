#!/usr/bin/env python3
"""Encode a secret into an image using a keyed, sparse LSB channel.

Only a few hundred LSBs (selected by a SHA-256 keystream) are touched, so the
global statistics of the image are essentially unchanged.
"""
import sys, hashlib, struct
from PIL import Image

KEY = b"matterhorn-covert-channel-v1"
MAGIC = b"STG1"


def bit_positions(nbits, npixels):
    """Deterministically yield unique (pixel_index, channel) pairs."""
    used = set()
    i = 0
    out = []
    while len(out) < nbits:
        h = hashlib.sha256(KEY + i.to_bytes(8, "big")).digest()
        i += 1
        p = int.from_bytes(h[0:8], "big") % npixels
        c = h[8] % 3
        if (p, c) in used:
            continue
        used.add((p, c))
        out.append((p, c))
    return out


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode("utf-8")
    payload = MAGIC + struct.pack(">I", len(data)) + data
    payload += hashlib.sha256(payload).digest()[:4]

    im = Image.open(inp).convert("RGB")
    w, h = im.size
    px = im.load()
    npixels = w * h
    bits = []
    for byte in payload:
        for b in range(7, -1, -1):
            bits.append((byte >> b) & 1)

    for bit, (p, c) in zip(bits, bit_positions(len(bits), npixels)):
        x, y = p % w, p // w
        v = list(px[x, y])
        v[c] = (v[c] & 0xFE) | bit
        px[x, y] = tuple(v)

    im.save(outp, format="PNG", optimize=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
