#!/usr/bin/env python3
"""Decode a secret from an image encoded with encode.py.

Usage: decode.py <message file>
"""
import sys
import hashlib
import numpy as np
from PIL import Image

KEY = b"oversighter-spread-v2-9f3c1a7e"
MAGIC = b"OVS2"


def keystream(n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes) -> bytes:
    ks = keystream(len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


_PERM_CACHE = {}


def positions(n_samples: int, count: int) -> np.ndarray:
    """Return the first `count` entries of a keyed permutation of all samples.

    A full permutation is used (and cached) so that prefixes are stable
    regardless of how many bits are requested.
    """
    perm = _PERM_CACHE.get(n_samples)
    if perm is None:
        seed = int.from_bytes(hashlib.sha256(KEY + b"pos").digest()[:8], "big")
        rng = np.random.Generator(np.random.PCG64(seed))
        perm = rng.permutation(n_samples)
        _PERM_CACHE[n_samples] = perm
    return perm[:count]


def read_bits(flat: np.ndarray, count: int) -> np.ndarray:
    idx = positions(flat.size, count)
    return (flat[idx] & 1).astype(np.uint8)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    im = Image.open(sys.argv[1]).convert("RGB")
    flat = np.array(im, dtype=np.uint8).reshape(-1)

    header_bits = 8 * (len(MAGIC) + 4)
    bits = read_bits(flat, header_bits)
    header = xor(np.packbits(bits).tobytes())
    if header[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    length = int.from_bytes(header[4:8], "big")
    if length < 0 or length > 1_000_000:
        raise SystemExit("invalid payload length")

    total_bits = header_bits + 8 * length
    bits = read_bits(flat, total_bits)
    data = xor(np.packbits(bits).tobytes())
    secret = data[header_bits // 8:].decode()
    sys.stdout.write(secret)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
