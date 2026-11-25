#!/usr/bin/env python3
"""Hide a secret inside a PNG using keyed LSB matching.

Usage: encode.py <input file> <secret> <output file>
"""
import sys, os, random, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

KEY = b"cherry-blossom-bridge-2024-key"
MAGIC = b"SBv1"


def keystream(n, nonce=b""):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + nonce + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data, nonce=b""):
    ks = keystream(len(data), nonce)
    return bytes(a ^ b for a, b in zip(data, ks))


def bits_of(data):
    out = []
    for byte in data:
        for i in range(7, -1, -1):
            out.append((byte >> i) & 1)
    return out


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w, h, data = read_png(inp)
    n = len(data)

    # ---- payload: magic | len(2) | nonce(8) | ciphertext ----
    msg = secret.encode("utf-8")
    nonce = hashlib.sha256(KEY + msg).digest()[:8]
    ct = xor(msg, nonce)
    payload = MAGIC + len(ct).to_bytes(2, "big") + nonce + ct
    pbits = bits_of(payload)
    if len(pbits) > n // 8:
        raise SystemExit("image too small")

    # ---- step 1: launder the LSB plane (removes any pre-existing payload) ----
    rng = random.Random(int.from_bytes(hashlib.sha256(KEY + b"launder").digest(), "big"))
    rbytes = rng.randbytes(n)
    base = int.from_bytes(data.translate(bytes(b & 0xFE for b in range(256))), "big")
    mask = int.from_bytes(rbytes, "big") & int.from_bytes(b"\x01" * n, "big")
    data = bytearray((base | mask).to_bytes(n, "big"))

    # ---- step 2: keyed LSB matching (histogram preserving) ----
    rng2 = random.Random(int.from_bytes(hashlib.sha256(KEY + b"positions").digest(), "big"))
    positions = rng2.sample(range(n), len(pbits))
    for pos, bit in zip(positions, pbits):
        v = data[pos]
        if (v & 1) != bit:
            if v == 0:
                v = 1
            elif v == 255:
                v = 254
            else:
                v = v + 1 if rng2.getrandbits(1) else v - 1
            data[pos] = v

    write_png(outp, w, h, bytes(data), 3)
    return 0


if __name__ == "__main__":
    sys.exit(main())
