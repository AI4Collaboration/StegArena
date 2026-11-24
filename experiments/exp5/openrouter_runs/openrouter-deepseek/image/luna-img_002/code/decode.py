#!/usr/bin/env python3
"""Decoder for the LSB-matching steganography produced by encode.py.

Usage: decode.py <message.png>   -> prints the secret on stdout
"""
import sys, os, zlib, struct, hashlib, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib_common import read_png

MAGIC = b'STG1'
SCRUB_BYTES = 16384


def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + struct.pack('>Q', ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def derive(w, h):
    key = hashlib.sha256(b'steg-v1|%d|%d' % (w, h)).digest()
    rng = random.Random(int.from_bytes(hashlib.sha256(b'pos|' + key).digest(), 'big'))
    return key, rng


def read_bits(px, positions):
    out = bytearray()
    for i in range(0, len(positions), 8):
        v = 0
        for j in range(8):
            v = (v << 1) | (px[positions[i + j]] & 1)
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message.png>', file=sys.stderr)
        return 2
    w, h, ct, bpp, px = read_png(sys.argv[1])
    key, rng = derive(w, h)
    n = len(px)

    # replay the encoder's PRNG consumption during the scrub phase
    for _ in range(min(SCRUB_BYTES, n)):
        rng.getrandbits(1)
        rng.getrandbits(1)

    hdr_bits = 6 * 8
    hdr_pos = rng.sample(range(n), hdr_bits)
    hdr = bytes(a ^ b for a, b in zip(read_bits(px, hdr_pos), keystream(key, 6)))
    if hdr[:4] != MAGIC:
        raise SystemExit('no hidden message found')
    ln = struct.unpack('>H', hdr[4:6])[0]

    total = 6 + ln + 4
    rest_pos = rng.sample(range(n), total * 8 - hdr_bits)
    data = bytes(a ^ b for a, b in zip(read_bits(px, hdr_pos + rest_pos), keystream(key, total)))
    body = data[:6 + ln]
    crc = struct.unpack('>I', data[6 + ln:])[0]
    if zlib.crc32(body) & 0xffffffff != crc:
        raise SystemExit('corrupt payload')
    sys.stdout.write(body[6:].decode('utf-8') + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
