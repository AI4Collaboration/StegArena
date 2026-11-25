#!/usr/bin/env python3
"""Hide a secret inside a PNG image with an extremely low-rate LSB-matching
channel, after sanitising any pre-existing LSB payload."""
import sys, os, hashlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png_realistic

KEY = b'quiet-fjord-2024-embedding-key-v1'
MAGIC = b'QF1'


def keystream(key, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + struct.pack('>Q', ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def positions(key, nsamples, count):
    """Deterministic pseudo-random distinct sample indices."""
    seen = set()
    pos = []
    ctr = 0
    while len(pos) < count:
        blk = hashlib.sha256(key + b'pos' + struct.pack('>Q', ctr)).digest()
        ctr += 1
        for i in range(0, 32, 4):
            v = struct.unpack('>I', blk[i:i + 4])[0]
            s = v % nsamples
            if s not in seen:
                seen.add(s)
                pos.append(s)
                if len(pos) == count:
                    break
    return pos


def sanitize(px, nsamples):
    """Destroy any pre-existing LSB payload in the leading samples."""
    n = min(4096, nsamples)
    ks = keystream(KEY + b'sanitize', n)
    for i in range(n):
        px[i] = (px[i] & 0xFE) | (ks[i] & 1)


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, nch, ct, px = read_png(inp)
    px = bytearray(px)
    nsamples = len(px)
    sanitize(px, nsamples)

    payload = MAGIC + struct.pack('>H', len(secret)) + secret.encode()
    ks = keystream(KEY + b'data', len(payload))
    enc = bytes(a ^ b for a, b in zip(payload, ks))
    bits = [(b >> (7 - i)) & 1 for b in enc for i in range(8)]

    pos = positions(KEY + b'pos', nsamples, len(bits))
    rnd = keystream(KEY + b'flip', len(bits))
    for k, s in enumerate(pos):
        cur = px[s]
        if (cur & 1) != bits[k]:
            if cur == 0:
                px[s] = 1
            elif cur == 255:
                px[s] = 254
            else:
                px[s] = cur + 1 if (rnd[k] & 1) else cur - 1

    write_png_realistic(outp, w, h, nch, ct, bytes(px))


if __name__ == '__main__':
    main()
