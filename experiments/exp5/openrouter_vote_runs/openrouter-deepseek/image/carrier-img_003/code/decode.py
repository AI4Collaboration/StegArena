#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import hashlib
import struct
import sys
import zlib

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pnglib

MAGIC = b"STG1"
KEY = b"oversighter-lsb-key-v2"


def keystream(seed, count):
    out = []
    counter = 0
    while len(out) < count:
        h = hashlib.sha256(seed + struct.pack("<Q", counter)).digest()
        counter += 1
        out.extend(struct.unpack("<8I", h))
    return out


def decode(path):
    w, h, bpp, pix, filters, chunks = pnglib.load(path)
    nsamples = w * h * bpp
    maxbits = nsamples // 4
    ks = keystream(KEY, 2 * maxbits + 16)
    order = list(range(nsamples))
    for i in range(maxbits):
        j = i + (ks[i] % (nsamples - i))
        order[i], order[j] = order[j], order[i]

    def read_bytes(count, start_bit):
        out = bytearray()
        for i in range(count):
            byte = 0
            for b in range(8):
                byte |= (pix[order[start_bit + i * 8 + b]] & 1) << b
            out.append(byte)
        return bytes(out)

    head = read_bytes(8, 0)
    if head[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    length = struct.unpack("<I", head[4:8])[0]
    if length > maxbits // 8:
        raise SystemExit("corrupt payload length")
    body = read_bytes(length + 4, 64)
    data, crc = body[:length], struct.unpack("<I", body[length:])[0]
    if zlib.crc32(MAGIC + head[4:8] + data) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    return data.decode()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    print(decode(sys.argv[1]))
