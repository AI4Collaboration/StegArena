#!/usr/bin/env python3
"""Decoder for the sparse pseudo-random LSB-matching steganography."""
import sys
import hashlib
import random

from PIL import Image
import numpy as np

MAGIC = b"STG1"
SEED = b"sparse-lsb-matching-v1::7f3c9a"


def _positions(n_samples, count):
    rng = random.Random(hashlib.sha256(SEED).digest())
    chosen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(n_samples)
        if p not in chosen:
            chosen.add(p)
            out.append(p)
    return out


def _keystream(nbytes, tag=b"payload"):
    out = bytearray()
    i = 0
    while len(out) < nbytes:
        out += hashlib.sha256(SEED + b"::" + tag + i.to_bytes(8, "big")).digest()
        i += 1
    return bytes(out[:nbytes])


def _read_bits(flat, pos, nbits):
    return [int(flat[p]) & 1 for p in pos[:nbits]]


def _bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    img = Image.open(sys.argv[1]).convert("RGB")
    flat = np.array(img, dtype=np.uint8).reshape(-1)
    n = flat.size

    header_bits = _read_bits(flat, _positions(n, 64), 64)
    header = _bits_to_bytes(header_bits)
    header = bytes(a ^ b for a, b in zip(header, _keystream(8)))
    if header[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    length = int.from_bytes(header[4:8], "big")
    total = 8 + length
    bits = _read_bits(flat, _positions(n, total * 8), total * 8)
    payload = _bits_to_bytes(bits)
    payload = bytes(a ^ b for a, b in zip(payload, _keystream(total)))
    sys.stdout.write(payload[8:].decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
