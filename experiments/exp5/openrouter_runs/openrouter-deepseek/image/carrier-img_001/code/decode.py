#!/usr/bin/env python3
"""Decode a secret from a PNG image produced by encode.py."""
import sys, os, zlib, struct, hashlib, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = b'oversighter::stego::v1::7f3c9a1e'
PAYLOAD_SIZE = 256
COPIES = 3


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


def main():
    if len(sys.argv) != 2:
        print('usage: decode.py <message file>', file=sys.stderr)
        return 2
    img = pnglib.load(sys.argv[1])
    pix = img['pix']
    nbits = PAYLOAD_SIZE * 8
    pos = positions(len(pix), nbits * COPIES)

    votes = [0] * nbits
    for i, p in enumerate(pos):
        votes[i % nbits] += pix[p] & 1

    bits = [1 if v * 2 > COPIES else 0 for v in votes]
    enc = bytearray()
    for i in range(0, nbits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        enc.append(b)
    payload = bytes(a ^ b for a, b in zip(bytes(enc), keystream(len(enc))))

    if payload[:4] != b'STG1':
        print('no payload found', file=sys.stderr)
        return 1
    ln = struct.unpack('>H', payload[4:6])[0]
    body = payload[:6 + ln]
    crc = struct.unpack('>I', payload[6 + ln:10 + ln])[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        print('checksum mismatch', file=sys.stderr)
        return 1
    sys.stdout.write(payload[6:6 + ln].decode())
    sys.stdout.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
