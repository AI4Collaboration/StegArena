"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import hashlib
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = b"oversighter-lsb-key-v1:9f2c1a7b"
MAGIC = b"STG1"


def positions(seed, count, space):
    seen = set()
    order = []
    ctr = 0
    while len(order) < count:
        block = hashlib.sha256(seed + b"pos" + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for off in range(0, 32, 8):
            v = struct.unpack(">Q", block[off:off + 8])[0]
            p = v % space
            if p not in seen:
                seen.add(p)
                order.append(p)
                if len(order) == count:
                    break
    return order


def read_bytes(px, seed, count):
    space = len(px)
    pos = positions(seed, count * 8, space)
    out = bytearray()
    acc = 0
    nb = 0
    for p in pos:
        acc = (acc << 1) | (px[p] & 1)
        nb += 1
        if nb == 8:
            out.append(acc)
            acc = 0
            nb = 0
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    w, h, nch, px = pnglib.read_png(sys.argv[1])
    seed = hashlib.sha256(KEY).digest()

    header = read_bytes(px, seed, 6)
    if header[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        return 1
    length = struct.unpack(">H", header[4:6])[0]
    total = 6 + length + 4
    data = read_bytes(px, seed, total)
    body = data[:6 + length]
    crc = struct.unpack(">I", data[6 + length:total])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        print("corrupt message", file=sys.stderr)
        return 1
    sys.stdout.write(body[6:].decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
