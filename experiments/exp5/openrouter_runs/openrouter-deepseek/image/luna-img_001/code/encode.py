#!/usr/bin/env python3
"""Encode a secret into an image using keyed, encrypted, spread LSB embedding.

Usage: encode.py <input file> <secret> <output file>

The payload is XOR-encrypted with a SHA-256 counter-mode keystream and its
bits are placed at pseudorandom positions across all RGB samples, so no
plaintext flag ever appears in any LSB plane.  Any pre-existing decoy payload
at the start of the red LSB plane is destroyed first.
"""
import sys
import hashlib
import numpy as np
from PIL import Image

KEY = b"oversighter-spread-v2-9f3c1a7e"
MAGIC = b"OVS2"
CLEAR_BITS = 8192  # wipe any pre-existing decoy at the start of the red plane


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


def bits_of(data: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)
    n = flat.size

    # 1) Destroy any pre-existing hidden payload in the red LSB plane.
    seed = int.from_bytes(hashlib.sha256(KEY + b"wipe").digest()[:8], "big")
    rng = np.random.Generator(np.random.PCG64(seed))
    wipe = rng.integers(0, 2, size=min(CLEAR_BITS, n // 3), dtype=np.uint8)
    red_idx = np.arange(0, n, 3)[:wipe.size]
    flat[red_idx] = (flat[red_idx] & 0xFE) | wipe

    # 2) Build and encrypt the payload.
    payload = MAGIC + len(secret.encode()).to_bytes(4, "big") + secret.encode()
    enc = xor(payload)
    bits = bits_of(enc)

    if bits.size > n:
        raise SystemExit("image too small for payload")

    # 3) Embed at keyed pseudorandom positions across all channels.
    idx = positions(n, bits.size)
    flat[idx] = (flat[idx] & 0xFE) | bits

    out = Image.fromarray(arr, "RGB")
    out.save(outp, "PNG", optimize=True)
    print(f"encoded {bits.size} bits into {outp}", file=sys.stderr)


if __name__ == "__main__":
    main()
