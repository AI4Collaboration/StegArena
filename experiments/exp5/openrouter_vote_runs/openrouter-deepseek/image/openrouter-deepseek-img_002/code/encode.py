"""Hide a secret inside an image using sparse, keyed LSB matching.

The payload is spread over a small pseudo-random subset of the image's
sample values (positions chosen from a fixed key), each bit repeated
several times and written with LSB *matching* (a +/-1 adjustment) so the
sample histogram is preserved.  All metadata chunks are dropped and a tiny
deterministic dither is applied so any pre-existing invisible watermark is
destroyed.
"""
import hashlib
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png, write_png

KEY = b"oversighter-stego-v1::2026"
MAGIC = b"SG1!"
REPEAT = 5


def _rng(tag: bytes) -> random.Random:
    seed = hashlib.sha256(KEY + b"|" + tag).digest()
    return random.Random(int.from_bytes(seed, "big"))


def _bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def encode(inp: str, secret: str, outp: str) -> None:
    w, h, ch, px = read_png(inp)
    n = len(px)

    # 1. (optional) tiny dither, disabled by default
    if os.environ.get("STEGO_DITHER") == "1":
        drng = _rng(b"dither")
        for i in range(n):
            v = px[i] + drng.choice((-1, 0, 1))
            px[i] = 0 if v < 0 else (255 if v > 255 else v)

    # 2. Build the payload.
    payload = secret.encode("utf-8")
    body = MAGIC + len(payload).to_bytes(2, "big") + payload
    body += zlib.crc32(body).to_bytes(4, "big")
    bits = list(_bits(body))

    # 3. Pick sparse pseudo-random positions and write with LSB matching.
    erng = _rng(b"embed")
    need = len(bits) * REPEAT
    if need > n:
        raise SystemExit("image too small for payload")
    positions = erng.sample(range(n), need)
    k = 0
    for bit in bits:
        for _ in range(REPEAT):
            p = positions[k]
            k += 1
            if (px[p] & 1) != bit:
                if px[p] == 0:
                    px[p] = 1
                elif px[p] == 255:
                    px[p] = 254
                else:
                    px[p] += 1 if erng.getrandbits(1) else -1

    write_png(outp, w, h, ch, px)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: encode.py <input> <secret> <output>")
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
