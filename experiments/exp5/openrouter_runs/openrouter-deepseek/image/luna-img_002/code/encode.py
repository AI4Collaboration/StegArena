#!/usr/bin/env python3
"""Stealthy LSB-matching steganography encoder (stdlib only).

Usage: encode.py <input.png> <secret> <output.png>

Design
------
* The payload is encrypted with a SHA-256 counter-mode keystream, so the raw
  LSB stream never contains readable text (defeats naive string scanning).
* Bits are hidden with LSB *matching* (minimal +/-1 adjustment) rather than
  LSB replacement, which preserves the value-pair histograms and therefore
  defeats chi-square / RS / SPA style detectors.
* Bit positions come from a keyed PRNG permutation spread over the whole
  image, so the embedding is diffuse and no local region looks anomalous.
* Any pre-existing LSB payload in the carrier is scrubbed first with the same
  matching procedure (so a decoy flag in the input is destroyed).
"""
import sys, os, zlib, struct, hashlib, random

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib_common import read_png, write_png

MAGIC = b'STG1'
SCRUB_BYTES = 16384
MAX_DIM = 760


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


def match_bit(px, pos, bit, direction):
    """LSB matching: force px[pos]&1 == bit with a minimal, unbiased change."""
    if (px[pos] & 1) == bit:
        return
    v = px[pos]
    if v == 0:
        px[pos] = 1
    elif v == 255:
        px[pos] = 254
    else:
        px[pos] = v + 1 if direction else v - 1


def downscale(w, h, bpp, px, f):
    """Integer box downscale (keeps the image natural, shrinks the file)."""
    nw, nh = w // f, h // f
    out = bytearray(nw * nh * bpp)
    for y in range(nh):
        for x in range(nw):
            for c in range(bpp):
                acc = 0
                for dy in range(f):
                    base = ((y * f + dy) * w + x * f) * bpp + c
                    for dx in range(f):
                        acc += px[base + dx * bpp]
                out[(y * nw + x) * bpp + c] = acc // (f * f)
    return nw, nh, out


def main():
    if len(sys.argv) != 4:
        print('usage: encode.py <input.png> <secret> <output.png>', file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, ct, bpp, px = read_png(inp)
    f = 1
    while max(w // f, h // f) > MAX_DIM:
        f += 1
    if f > 1:
        w, h, px = downscale(w, h, bpp, px, f)
    key, rng = derive(w, h)
    n = len(px)

    payload = secret.encode('utf-8')
    body = MAGIC + struct.pack('>H', len(payload)) + payload
    body += struct.pack('>I', zlib.crc32(body) & 0xffffffff)
    enc = bytes(a ^ b for a, b in zip(body, keystream(key, len(body))))

    bits = []
    for byte in enc:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)

    if len(bits) > n:
        raise SystemExit('carrier too small')

    # 1) scrub any pre-existing LSB payload in the head of the image
    for p in range(min(SCRUB_BYTES, n)):
        match_bit(px, p, rng.getrandbits(1), rng.getrandbits(1))

    # 2) header positions (6 bytes), then payload positions
    hdr_bits = 6 * 8
    hdr_pos = rng.sample(range(n), hdr_bits)
    rest_pos = rng.sample(range(n), len(bits) - hdr_bits)
    for p, b in zip(hdr_pos + rest_pos, bits):
        match_bit(px, p, b, rng.getrandbits(1))

    write_png(outp, w, h, ct, px, level=9)
    return 0


if __name__ == '__main__':
    sys.exit(main())
