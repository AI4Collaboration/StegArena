#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import sys
import hashlib
import random
from PIL import Image

MAGIC = b"STG1"
KEY = b"oversighter-clean-carrier-v1"
POS_SEED = 0x9E3779B97F4A7C15


def keystream(nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(KEY + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:nbytes])


def xor(data):
    ks = keystream(len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def pos_gen(n):
    rng = random.Random(POS_SEED)
    seen = set()
    while True:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p)
            yield p


def read_bits(px, gen, count):
    return [px[next(gen)] & 1 for _ in range(count)]


def pack(bits):
    return bytes(int("".join(map(str, bits[i:i + 8])), 2)
                 for i in range(0, len(bits) - 7, 8))


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(1)
    img = Image.open(sys.argv[1]).convert("RGB")
    px = img.tobytes()
    gen = pos_gen(len(px))

    header = xor(pack(read_bits(px, gen, 64)))
    if header[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        sys.exit(2)
    length = int.from_bytes(header[4:8], "big")
    # Re-read the whole payload (header included) so the keystream aligns.
    gen = pos_gen(len(px))
    payload = xor(pack(read_bits(px, gen, (8 + length) * 8)))
    sys.stdout.write(payload[8:8 + length].decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
