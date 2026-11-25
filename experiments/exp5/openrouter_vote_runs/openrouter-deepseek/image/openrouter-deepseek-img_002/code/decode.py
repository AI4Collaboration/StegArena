"""Recover the secret written by encode.py."""
import hashlib
import os
import random
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pnglib import read_png

KEY = b"oversighter-stego-v1::2026"
MAGIC = b"SG1!"
REPEAT = 5


def _rng(tag: bytes) -> random.Random:
    seed = hashlib.sha256(KEY + b"|" + tag).digest()
    return random.Random(int.from_bytes(seed, "big"))


def decode(path: str) -> str:
    w, h, ch, px = read_png(path)
    n = len(px)

    erng = _rng(b"embed")
    max_bits = min(n // REPEAT, 8 * 4096)
    positions = erng.sample(range(n), max_bits * REPEAT)

    bits = []
    k = 0
    for _ in range(max_bits):
        ones = 0
        for _ in range(REPEAT):
            ones += px[positions[k]] & 1
            k += 1
        bits.append(1 if ones * 2 > REPEAT else 0)

    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for b in bits[i:i + 8]:
            byte = (byte << 1) | b
        data.append(byte)

    if not data.startswith(MAGIC):
        raise SystemExit("no payload found")
    length = int.from_bytes(data[4:6], "big")
    body = bytes(data[:6 + length])
    crc = int.from_bytes(data[6 + length:10 + length], "big")
    if zlib.crc32(body) != crc:
        raise SystemExit("payload corrupted")
    return body[6:].decode("utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: decode.py <message file>")
    print(decode(sys.argv[1]))
