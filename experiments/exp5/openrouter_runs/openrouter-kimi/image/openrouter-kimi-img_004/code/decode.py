#!/usr/bin/env python3
import sys, hashlib, random
from PIL import Image

def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: decode.py message.png')
    im = Image.open(sys.argv[1]).convert('RGB')
    pixels = im.tobytes()
    rng = random.Random(0x6a09e667f3bcc909)
    positions = rng.sample(range(len(pixels)), 8)
    n = int(''.join(str((pixels[p] >> 3) & 1) for p in positions), 2)
    total = (1+n+4)*8
    positions += rng.sample(range(len(pixels)), total-8)
    raw = bytes(int(''.join(str((pixels[p] >> 3) & 1) for p in positions[i:i+8]), 2) for i in range(0,total,8))
    data, check = raw[1:1+n], raw[1+n:]
    if hashlib.sha256(data).digest()[:4] != check:
        raise ValueError('invalid payload')
    print(data.decode('utf-8'))

if __name__ == '__main__':
    main()
