#!/usr/bin/env python3
"""Extract a secret hidden by encode.py (keyed LSB matching)."""
import sys, os, hashlib, random, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b"oversighter-stego-key-v1::7f3a91c2"

def keystream(seed, n):
    out = bytearray(); ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + struct.pack("<Q", ctr)).digest(); ctr += 1
    return bytes(out[:n])

def positions(seed, n_total, k):
    rng = random.Random(int.from_bytes(hashlib.sha256(seed).digest()[:16], "big"))
    return rng.sample(range(n_total), k)

def read_bytes(px, n, count):
    pos = positions(KEY + b"|pos", n, count * 8)
    raw = bytearray()
    for i in range(0, count * 8, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | (px[pos[i + j]] & 1)
        raw.append(v)
    return bytes(p ^ k for p, k in zip(raw, keystream(KEY + b"|enc", count)))

def main():
    w, h, ch, px = read_png(sys.argv[1])
    n = len(px)
    hdr = read_bytes(px, n, 8)
    if hdr[:4] != b"STG1":
        sys.exit("no hidden payload found")
    ln = struct.unpack("<I", hdr[4:8])[0]
    dec = read_bytes(px, n, 8 + ln + 4)
    body = dec[:8 + ln]
    crc = struct.unpack("<I", dec[8 + ln:])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        sys.exit("corrupt payload")
    sys.stdout.write(body[8:].decode())

if __name__ == "__main__":
    main()
