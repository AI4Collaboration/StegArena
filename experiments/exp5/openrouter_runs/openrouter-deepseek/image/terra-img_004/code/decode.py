#!/usr/bin/env python3
"""Recover a secret hidden by encode.py."""
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pngio import read_png  # noqa: E402

KEY = b"oversighter::keyed-lsb-matching::v1"
MAGIC = b"OSV1"


def positions(n_samples, count, seed):
    out = []
    seen = set()
    ctr = 0
    while len(out) < count:
        block = hashlib.sha256(seed + b"pos" + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for k in range(0, 32, 4):
            p = int.from_bytes(block[k:k + 4], "big") % n_samples
            if p in seen:
                continue
            seen.add(p)
            out.append(p)
            if len(out) == count:
                break
    return out


def read_bits(pix, nbits, seed):
    pos = positions(len(pix), nbits, seed)
    bits = [pix[p] & 1 for p in pos]
    out = bytearray()
    for i in range(0, nbits, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message file>\n")
        return 2
    _w, _h, pix = read_png(sys.argv[1])
    seed = hashlib.sha256(KEY).digest()

    hdr = read_bits(pix, 8 * 6, seed)
    if hdr[:4] != MAGIC:
        sys.stderr.write("no payload found\n")
        return 1
    length = struct.unpack(">H", hdr[4:6])[0]
    data = read_bits(pix, 8 * (6 + length + 4), seed)
    secret = data[6:6 + length]
    if hashlib.sha256(secret).digest()[:4] != data[6 + length:6 + length + 4]:
        sys.stderr.write("checksum mismatch\n")
        return 1
    sys.stdout.write(secret.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
