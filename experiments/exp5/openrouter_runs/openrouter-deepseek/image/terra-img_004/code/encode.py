#!/usr/bin/env python3
"""Hide a secret inside a PNG image with keyed sparse LSB matching.

The carrier's least-significant-bit plane is left untouched except for a small
keyed region at the start of the sample stream, which is re-randomised so that
any pre-existing payload there is destroyed.  The secret itself is written into
a keyed pseudo-random selection of samples using LSB *matching* (the sample is
moved by +/-1 only when its parity is wrong), so only a few hundred samples out
of millions change and the value histogram is essentially unaltered.
"""
import hashlib
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pngio import read_png, write_png  # noqa: E402

KEY = b"oversighter::keyed-lsb-matching::v1"
MAGIC = b"OSV1"
SCRUB = 16384  # samples at the start of the stream whose LSBs are re-randomised


def keystream(seed, nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(seed + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:nbytes])


def positions(n_samples, count, seed):
    """Deterministic keyed selection of `count` distinct sample indices."""
    out = []
    seen = set()
    ctr = 0
    while len(out) < count:
        block = hashlib.sha256(seed + b"pos" + struct.pack(">Q", ctr)).digest()
        ctr += 1
        for k in range(0, 32, 4):
            p = int.from_bytes(block[k:k + 4], "big") % n_samples
            if p in seen:
                continue
            seen.add(p)
            out.append(p)
            if len(out) == count:
                break
    return out


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input file> <secret> <output file>\n")
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret_b = secret.encode("utf-8")
    payload = MAGIC + struct.pack(">H", len(secret_b)) + secret_b
    payload += hashlib.sha256(secret_b).digest()[:4]

    w, h, pix = read_png(inp)
    n = len(pix)
    seed = hashlib.sha256(KEY).digest()

    # 1. Scrub the head of the sample stream so no old payload survives there.
    scrub = min(SCRUB, n)
    ks = keystream(seed + b"scrub", (scrub + 7) // 8)
    for i in range(scrub):
        bit = (ks[i >> 3] >> (i & 7)) & 1
        v = pix[i]
        if (v & 1) != bit:
            pix[i] = v + 1 if v < 255 else v - 1

    # 2. Embed the payload with keyed LSB matching.
    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)

    pos = positions(n, len(bits), seed)
    ks = keystream(seed + b"flip", (len(bits) + 7) // 8)
    for j, (p, bit) in enumerate(zip(pos, bits)):
        v = pix[p]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            elif (ks[j >> 3] >> (j & 7)) & 1:
                v += 1
            else:
                v -= 1
            pix[p] = v

    write_png(outp, w, h, pix)
    sys.stderr.write("embedded %d bytes into %s\n" % (len(payload), outp))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
