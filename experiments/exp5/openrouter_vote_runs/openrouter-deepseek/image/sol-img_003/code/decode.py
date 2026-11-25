#!/usr/bin/env python3
"""Recover the secret hidden by encode.py.

usage: decode.py <message file>
"""
import hashlib
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b"oversighter-v1|9f2c7a41d8e35b60|lsb-matching"
MAGIC = b"STG1"
N_SLOTS = 4096


def keystream(key, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def positions(nbytes, count):
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|pos").digest(), "big"))
    seen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(nbytes)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message file>\n")
        return 2
    w, h, ch, px = read_png(sys.argv[1])
    if ch not in (3, 4):
        rgb = bytearray(w * h * 3)
        for i in range(w * h):
            v = px[i * ch]
            rgb[i * 3:i * 3 + 3] = bytes((v, v, v))
        px, ch = rgb, 3

    pos = positions(len(px), N_SLOTS)
    bits = [px[p] & 1 for p in pos]
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        data.append(v)

    if bytes(data[:4]) != MAGIC:
        sys.stderr.write("no payload found\n")
        return 1
    ln = int.from_bytes(data[4:8], "big")
    ct = bytes(data[8:8 + ln])
    msg = bytes(a ^ b for a, b in zip(ct, keystream(KEY + b"|enc", ln)))
    sys.stdout.write(msg.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
