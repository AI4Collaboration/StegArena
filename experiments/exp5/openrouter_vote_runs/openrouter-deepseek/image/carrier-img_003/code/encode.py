#!/usr/bin/env python3
"""Hide a secret in a PNG with keyed LSB-matching steganography.

The carrier image is left structurally intact: all ancillary chunks (including
metadata) are preserved, the original per-row filter types are reused, and only
a tiny keyed subset of colour samples is touched (LSB matching, so roughly half
of the touched samples keep their value).

Usage: encode.py <input file> <secret> <output file>
"""
import hashlib
import struct
import sys
import zlib

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pnglib

MAGIC = b"STG1"
KEY = b"oversighter-lsb-key-v2"


def keystream(seed, count):
    """Deterministic stream of 32-bit words derived from a key."""
    out = []
    counter = 0
    while len(out) < count:
        h = hashlib.sha256(seed + struct.pack("<Q", counter)).digest()
        counter += 1
        out.extend(struct.unpack("<8I", h))
    return out


def build_payload(secret):
    body = MAGIC + struct.pack("<I", len(secret)) + secret
    return body + struct.pack("<I", zlib.crc32(body) & 0xFFFFFFFF)


def encode(inp, secret, outp):
    if isinstance(secret, str):
        secret = secret.encode()
    w, h, bpp, pix, filters, chunks = pnglib.load(inp)
    nsamples = w * h * bpp
    payload = build_payload(secret)
    bits = [(byte >> b) & 1 for byte in payload for b in range(8)]
    if len(bits) * 4 > nsamples:
        raise SystemExit("image too small for payload")

    ks = keystream(KEY, 2 * len(bits) + 16)
    # Keyed permutation prefix: pick distinct sample indices.
    order = list(range(nsamples))
    for i in range(len(bits)):
        j = i + (ks[i] % (nsamples - i))
        order[i], order[j] = order[j], order[i]

    for k, bit in enumerate(bits):
        idx = order[k]
        v = pix[idx]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if (ks[len(bits) + k] & 1) else v - 1
            pix[idx] = v

    pnglib.save(outp, w, h, bpp, pix, filters, chunks)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input file> <secret> <output file>")
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
