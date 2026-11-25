#!/usr/bin/env python3
"""Hide a secret inside a PNG image using sparse, keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>
"""
import hashlib
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png_raw, unfilter, write_png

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
    """Deterministic, collision-free pseudo-random pixel indices."""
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
    if len(sys.argv) != 4:
        print('usage: encode.py <input> <secret> <output>', file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ct, channels, raw = read_png_raw(inp)
    rows, filters = unfilter(w, h, channels, raw)
    if ct != 2 or channels != 3:
        raise SystemExit('expected 8-bit RGB png')

    sb = secret.encode('utf-8')
    blob = xor(len(sb).to_bytes(4, 'big') + zlib.compress(sb, 9), KEY + b'data')
    bits = []
    for byte in blob:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    npixels = w * h
    pos = positions(len(bits), npixels)
    for bit, p in zip(bits, pos):
        y, x = divmod(p, w)
        row = rows[y]
        c = channel_for(p)
        v = row[x * 3 + c]
        if (v & 1) != bit:
            # LSB matching: randomly step +1 or -1 (stay in range)
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if (splitmix64(p) & 1) else v - 1
            row[x * 3 + c] = v

    write_png(outp, w, h, ct, channels, rows, filters=filters)
    return 0


if __name__ == '__main__':
    sys.exit(main())
