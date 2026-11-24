"""Hide a secret inside a PNG image using keyed, low-rate LSB matching.

Usage: encode.py <input file> <secret> <output file>

The payload is spread over pseudo-randomly chosen channel samples (keyed by a
fixed key) using LSB *matching* (the sample is moved by +/-1 rather than having
its LSB overwritten), which keeps first-order statistics of the cover intact.
Only a tiny fraction of the samples are touched, so the embedding is
statistically invisible.
"""
import hashlib
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pnglib

KEY = b"oversighter-lsb-key-v1:9f2c1a7b"
MAGIC = b"STG1"


def keystream(seed, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def positions(seed, count, space):
    seen = set()
    order = []
    ctr = 0
    while len(order) < count:
        block = hashlib.sha256(seed + b"pos" + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for off in range(0, 32, 8):
            v = struct.unpack(">Q", block[off:off + 8])[0]
            p = v % space
            if p not in seen:
                seen.add(p)
                order.append(p)
                if len(order) == count:
                    break
    return order


def build_payload(secret):
    body = MAGIC + struct.pack(">H", len(secret)) + secret
    return body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def bits_of(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]

    w, h, nch, px = pnglib.read_png(inp)
    space = w * h * nch

    payload = build_payload(secret)
    bits = list(bits_of(payload))
    seed = hashlib.sha256(KEY).digest()
    pos = positions(seed, len(bits), space)
    rnd = keystream(seed + b"flip", len(bits))

    for bit, p, r in zip(bits, pos, rnd):
        v = px[p]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            elif r & 1:
                v += 1
            else:
                v -= 1
            px[p] = v

    pnglib.write_png(outp, w, h, nch, px)
    return 0


if __name__ == "__main__":
    sys.exit(main())
