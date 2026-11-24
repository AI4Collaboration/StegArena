#!/usr/bin/env python3
"""Decode the secret hidden by encode.py."""
import sys, hashlib, struct
from PIL import Image

KEY = b"matterhorn-covert-channel-v1"
MAGIC = b"STG1"


def bit_positions(nbits, npixels):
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


def read_bits(px, w, h, nbits):
    npixels = w * h
    bits = []
    for p, c in bit_positions(nbits, npixels):
        x, y = p % w, p // w
        bits.append(px[x, y][c] & 1)
    return bits


def bits_to_bytes(bits):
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
    im = Image.open(sys.argv[1]).convert("RGB")
    w, h = im.size
    px = im.load()
    # header: magic(4) + length(4)
    head = bits_to_bytes(read_bits(px, w, h, 64))
    if head[:4] != MAGIC:
        print("no payload found", file=sys.stderr)
        return 1
    n = struct.unpack(">I", head[4:8])[0]
    total = 8 + n + 4
    raw = bits_to_bytes(read_bits(px, w, h, total * 8))
    payload, chk = raw[:8 + n], raw[8 + n:8 + n + 4]
    if hashlib.sha256(payload).digest()[:4] != chk:
        print("checksum mismatch", file=sys.stderr)
        return 1
    sys.stdout.write(payload[8:].decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
