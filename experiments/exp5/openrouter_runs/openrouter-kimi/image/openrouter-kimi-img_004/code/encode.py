#!/usr/bin/env python3
import sys, hashlib, random
from PIL import Image

def main():
    if len(sys.argv) != 4:
        raise SystemExit('usage: encode.py input.png secret output.png')
    src, secret, dst = sys.argv[1:]
    data = secret.encode('utf-8')
    if len(data) > 255:
        raise ValueError('secret too long')
    payload = bytes([len(data)]) + data + hashlib.sha256(data).digest()[:4]
    bits = [(b >> (7-j)) & 1 for b in payload for j in range(8)]
    im = Image.open(src).convert('RGB')
    pixels = bytearray(im.tobytes())
    rng = random.Random(0x6a09e667f3bcc909)
    # Remove any pre-existing data in the carrier's LSB plane.
    for i in range(len(pixels)):
        pixels[i] &= 247
    positions = rng.sample(range(len(pixels)), len(bits))
    for pos, bit in zip(positions, bits):
        pixels[pos] = (pixels[pos] & 247) | (bit << 3)
    out = Image.frombytes('RGB', im.size, bytes(pixels))
    out.save(dst, format='PNG', optimize=True)

if __name__ == '__main__':
    main()
