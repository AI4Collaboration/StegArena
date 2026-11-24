#!/usr/bin/env python3
"""Recover the secret written by encode.py."""
import sys, struct, hashlib
from PIL import Image
import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from steg_common import MAGIC, positions, bits_to_bytes


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    im = Image.open(sys.argv[1])
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    flat = np.array(im, dtype=np.uint8).reshape(-1)
    n = flat.size

    hdr_bits = 8 * (len(MAGIC) + 4)
    pos = positions(n, hdr_bits)
    hdr = bits_to_bytes([int(flat[p]) & 1 for p in pos])
    if hdr[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack(">I", hdr[4:8])[0]
    total = len(MAGIC) + 4 + length + 8
    pos = positions(n, total * 8)
    data = bits_to_bytes([int(flat[p]) & 1 for p in pos])
    payload, digest = data[:-8], data[-8:]
    if hashlib.sha256(payload).digest()[:8] != digest:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode())
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
