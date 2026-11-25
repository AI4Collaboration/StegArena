#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import sys, os, random, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b"cherry-blossom-bridge-2024-key"
MAGIC = b"SBv1"


def keystream(n, nonce=b""):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + nonce + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data, nonce=b""):
    ks = keystream(len(data), nonce)
    return bytes(a ^ b for a, b in zip(data, ks))


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    w, h, data = read_png(sys.argv[1])
    n = len(data)
    seed = int.from_bytes(hashlib.sha256(KEY + b"positions").digest(), "big")
    rng2 = random.Random(seed)
    # header: magic(4) + len(2) + nonce(8) = 14 bytes
    hdr_bits = 14 * 8
    positions = rng2.sample(range(n), hdr_bits)
    hdr = bytearray()
    acc = 0
    for i, pos in enumerate(positions):
        acc = (acc << 1) | (data[pos] & 1)
        if i % 8 == 7:
            hdr.append(acc)
            acc = 0
    if bytes(hdr[:4]) != MAGIC:
        raise SystemExit("no payload found")
    ln = int.from_bytes(hdr[4:6], "big")
    nonce = bytes(hdr[6:14])
    total = hdr_bits + ln * 8
    rng2 = random.Random(seed)
    positions = rng2.sample(range(n), total)
    out = bytearray()
    acc = 0
    for i, pos in enumerate(positions):
        acc = (acc << 1) | (data[pos] & 1)
        if i % 8 == 7:
            out.append(acc)
            acc = 0
    ct = bytes(out[14:14 + ln])
    sys.stdout.write(xor(ct, nonce).decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
