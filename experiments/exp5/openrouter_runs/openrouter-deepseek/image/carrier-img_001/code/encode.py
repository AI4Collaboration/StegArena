#!/usr/bin/env python3
"""Encode a secret into a PNG image (LSB steganography, keyed spread)."""
import sys, os, zlib, struct, hashlib, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = b'oversighter::stego::v1::7f3c9a1e'
PAYLOAD_SIZE = 256          # fixed payload block size (bytes)
COPIES = 3                  # repetition factor


def keystream(n, key=KEY):
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(key + b'|ks|' + struct.pack('>Q', c)).digest()
        c += 1
    return bytes(out[:n])


def positions(nbytes, count, key=KEY):
    seed = int.from_bytes(hashlib.sha256(key + b'|pos|').digest(), 'big')
    rng = random.Random(seed)
    return rng.sample(range(nbytes), count)


def build_payload(secret: bytes) -> bytes:
    body = b'STG1' + struct.pack('>H', len(secret)) + secret
    body += struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF)
    if len(body) > PAYLOAD_SIZE:
        raise ValueError('secret too long')
    rnd = random.Random(int.from_bytes(hashlib.sha256(KEY + b'|pad|').digest(), 'big'))
    body += bytes(rnd.randrange(256) for _ in range(PAYLOAD_SIZE - len(body)))
    return body


def bits_of(data: bytes):
    out = []
    for b in data:
        for i in range(7, -1, -1):
            out.append((b >> i) & 1)
    return out


def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input> <secret> <output>', file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    img = pnglib.load(inp)
    pix = bytearray(img['pix'])
    nbytes = len(pix)

    payload = build_payload(secret)
    enc = bytes(a ^ b for a, b in zip(payload, keystream(len(payload))))
    bits = bits_of(enc)
    total = len(bits) * COPIES
    pos = positions(nbytes, total)

    k = 0
    for rep in range(COPIES):
        for bit in bits:
            p = pos[k]; k += 1
            pix[p] = (pix[p] & 0xFE) | bit

    img['pix'] = pix
    pnglib.save(outp, img, keep_others=False)
    return 0


if __name__ == '__main__':
    sys.exit(main())
