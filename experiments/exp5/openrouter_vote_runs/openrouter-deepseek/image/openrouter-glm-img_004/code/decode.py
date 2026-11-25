#!/usr/bin/env python3
"""Decode a secret written by encode.py.

Usage: decode.py <message file>
"""
import sys
import hmac
import hashlib
import random
import struct

from PIL import Image

KEY = b"oversighter/sparse-lsb-matching/v3"
MAGIC = b"SG3\x01"
REPEAT = 9
HEADER_LEN = len(MAGIC) + 8 + 2


def keystream(key: bytes, nonce: bytes, n: int) -> bytes:
    out = bytearray()
    counter = 0
    while len(out) < n:
        out += hashlib.sha256(key + nonce + struct.pack(">I", counter)).digest()
        counter += 1
    return bytes(out[:n])


def positions(n_values: int, count: int):
    seed = hashlib.sha256(KEY + b"|pos|").digest()
    rng = random.Random(int.from_bytes(seed, "big"))
    return rng.sample(range(n_values), count)


def read_bytes(arr, n_values, nbytes):
    total_bits = nbytes * 8
    pos = positions(n_values, total_bits * REPEAT)
    raw = [arr[p] & 1 for p in pos]
    out = bytearray()
    for i in range(total_bits):
        chunk = raw[i * REPEAT:(i + 1) * REPEAT]
        out.append(1 if sum(chunk) * 2 > len(chunk) else 0)
    data = bytearray()
    for i in range(0, total_bits, 8):
        v = 0
        for b in out[i:i + 8]:
            v = (v << 1) | b
        data.append(v)
    return bytes(data)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    im = Image.open(sys.argv[1]).convert("RGB")
    arr = im.tobytes()
    n_values = len(arr)

    hdr = read_bytes(arr, n_values, HEADER_LEN)
    if hdr[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        return 1
    nonce = hdr[4:12]
    length = struct.unpack(">H", hdr[12:14])[0]
    payload = read_bytes(arr, n_values, HEADER_LEN + length + 16)
    ct = payload[HEADER_LEN:HEADER_LEN + length]
    tag = payload[HEADER_LEN + length:HEADER_LEN + length + 16]
    if not hmac.compare_digest(tag, hmac.new(KEY, nonce + ct, hashlib.sha256).digest()[:16]):
        print("authentication failed", file=sys.stderr)
        return 1
    plain = bytes(a ^ b for a, b in zip(ct, keystream(KEY, nonce, length)))
    sys.stdout.write(plain.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
