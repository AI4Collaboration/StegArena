#!/usr/bin/env python3
import sys, os, hashlib, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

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


def main():
    w, h, nch, ct, px = read_png(sys.argv[1])
    nsamples = len(px)
    # header: 3 magic + 2 length = 5 bytes = 40 bits
    pos = positions(KEY + b'pos', nsamples, 40)
    bits = [px[s] & 1 for s in pos]
    hdr = bytes(int(''.join(str(b) for b in bits[i:i + 8]), 2) for i in range(0, 40, 8))
    ks = keystream(KEY + b'data', 5)
    hdr = bytes(a ^ b for a, b in zip(hdr, ks))
    if hdr[:3] != MAGIC:
        raise SystemExit('no payload found')
    ln = struct.unpack('>H', hdr[3:5])[0]
    total = 5 + ln
    pos = positions(KEY + b'pos', nsamples, total * 8)
    bits = [px[s] & 1 for s in pos]
    enc = bytes(int(''.join(str(b) for b in bits[i:i + 8]), 2) for i in range(0, total * 8, 8))
    ks = keystream(KEY + b'data', total)
    dec = bytes(a ^ b for a, b in zip(enc, ks))
    sys.stdout.write(dec[5:5 + ln].decode())


if __name__ == '__main__':
    main()
