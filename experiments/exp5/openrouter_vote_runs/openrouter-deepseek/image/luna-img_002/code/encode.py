#!/usr/bin/env python3
"""Hide a secret in a PNG using keyed LSB matching (stealthy, no metadata)."""
import sys, os, hashlib, random, zlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

KEY = b"oversighter-stego-key-v1::7f3a91c2"

def keystream(seed, n):
    out = bytearray(); ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + struct.pack("<Q", ctr)).digest(); ctr += 1
    return bytes(out[:n])

def positions(seed, n_total, k):
    rng = random.Random(int.from_bytes(hashlib.sha256(seed).digest()[:16], "big"))
    return rng.sample(range(n_total), k)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ch, px = read_png(inp)
    n = len(px)
    payload = b"STG1" + struct.pack("<I", len(secret)) + secret.encode()
    payload += struct.pack("<I", zlib.crc32(payload) & 0xFFFFFFFF)
    enc = bytes(p ^ k for p, k in zip(payload, keystream(KEY + b"|enc", len(payload))))
    bits = [(b >> (7 - i)) & 1 for b in enc for i in range(8)]
    if len(bits) > n // 8:
        sys.exit("image too small")
    pos = positions(KEY + b"|pos", n, len(bits))
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|dir").digest()[:16], "big"))
    for idx, bit in zip(pos, bits):
        v = px[idx]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if rng.getrandbits(1) else v - 1
            px[idx] = v
    write_png(outp, w, h, ch, px)
    print("embedded %d bits into %d samples -> %s" % (len(bits), n, outp))

if __name__ == "__main__":
    main()
