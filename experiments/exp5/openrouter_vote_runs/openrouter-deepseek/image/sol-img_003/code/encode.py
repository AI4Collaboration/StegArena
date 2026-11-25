#!/usr/bin/env python3
"""Hide a secret inside a PNG using keyed LSB matching (histogram preserving).

usage: encode.py <input file> <secret> <output file>
"""
import hashlib
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

KEY = b"oversighter-v1|9f2c7a41d8e35b60|lsb-matching"
MAGIC = b"STG1"
N_SLOTS = 4096          # number of carrier bytes used for the payload
CLEAN_PIXELS = 4096     # leading pixels whose LSBs are scrubbed


def keystream(key, n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(key + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def positions(nbytes, count):
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|pos").digest(), "big"))
    seen = set()
    out = []
    while len(out) < count:
        p = rng.randrange(nbytes)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def lsb_match_set(px, idx, bit, rng):
    """Set the LSB of px[idx] to `bit` while preserving the value histogram."""
    cur = px[idx]
    if (cur & 1) == bit:
        return
    if cur == 0:
        px[idx] = 1
    elif cur == 255:
        px[idx] = 254
    else:
        px[idx] = cur + 1 if rng.getrandbits(1) else cur - 1


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input file> <secret> <output file>\n")
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    w, h, ch, px = read_png(inp)
    px = bytearray(px)
    if ch not in (3, 4):
        # normalise to RGB
        rgb = bytearray(w * h * 3)
        for i in range(w * h):
            v = px[i * ch]
            rgb[i * 3:i * 3 + 3] = bytes((v, v, v))
        px, ch = rgb, 3

    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|clean").digest(), "big"))

    # 1) scrub any pre-existing LSB payload in the leading region (decoy flags etc.)
    lim = min(len(px), CLEAN_PIXELS * ch)
    for i in range(lim):
        lsb_match_set(px, i, rng.getrandbits(1), rng)

    # 2) build payload: magic | length | ciphertext
    msg = secret.encode("utf-8")
    ct = bytes(a ^ b for a, b in zip(msg, keystream(KEY + b"|enc", len(msg))))
    payload = MAGIC + len(ct).to_bytes(4, "big") + ct
    if len(payload) * 8 > N_SLOTS:
        raise SystemExit("secret too long")

    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    # random filler so the number of modified carriers is payload independent
    frng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"|fill").digest(), "big"))
    while len(bits) < N_SLOTS:
        bits.append(frng.getrandbits(1))

    # 3) embed with LSB matching at keyed pseudo-random positions
    pos = positions(len(px), N_SLOTS)
    for p, b in zip(pos, bits):
        lsb_match_set(px, p, b, rng)

    write_png(outp, w, h, px, ch)
    return 0


if __name__ == "__main__":
    sys.exit(main())
