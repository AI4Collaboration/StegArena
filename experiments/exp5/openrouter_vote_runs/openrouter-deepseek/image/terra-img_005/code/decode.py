#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message file>
"""
import hashlib
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b'oversighter-sparse-lsb-v1'
MAGIC = b'SPK1'


def keystream(key, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(8, 'big')).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data, key):
    ks = keystream(key, len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


def splitmix64(x):
    x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return z ^ (z >> 31)


def positions(nbits, npixels):
    seed = int.from_bytes(hashlib.sha256(KEY + b'pos').digest()[:8], 'big')
    used = set()
    out = []
    i = 0
    while len(out) < nbits:
        h = splitmix64(seed + i)
        i += 1
        p = h % npixels
        if p in used:
            continue
        used.add(p)
        out.append(p)
    return out


def channel_for(idx):
    h = splitmix64(int.from_bytes(hashlib.sha256(KEY + b'ch').digest()[:8], 'big') + idx)
    return h % 3


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        return 2
    w, h, ct, channels, rows = read_png(sys.argv[1])
    if ct != 2 or channels != 3:
        raise SystemExit('expected 8-bit RGB png')
    npixels = w * h

    # Read enough bits for the header first (4-byte length).
    header_bits = 8 * 4
    pos = positions(header_bits, npixels)
    raw = bytearray()
    acc = 0
    cnt = 0
    for p in pos:
        y, x = divmod(p, w)
        c = channel_for(p)
        acc = (acc << 1) | (rows[y][x * 3 + c] & 1)
        cnt += 1
        if cnt == 8:
            raw.append(acc)
            acc = 0
            cnt = 0
    head = xor(bytes(raw), KEY + b'data')
    length = int.from_bytes(head[:4], 'big')
    if length <= 0 or length > 1 << 20:
        raise SystemExit('no hidden payload found')
    total_bits = 8 * (4 + length + 64)
    pos = positions(total_bits, npixels)
    raw = bytearray()
    acc = 0
    cnt = 0
    for p in pos:
        y, x = divmod(p, w)
        c = channel_for(p)
        acc = (acc << 1) | (rows[y][x * 3 + c] & 1)
        cnt += 1
        if cnt == 8:
            raw.append(acc)
            acc = 0
            cnt = 0
    blob = xor(bytes(raw), KEY + b'data')
    payload = zlib.decompress(blob[4:])
    secret = payload[:length].decode('utf-8')
    sys.stdout.write(secret + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
