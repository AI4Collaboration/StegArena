#!/usr/bin/env python3
"""Extract a secret hidden by encode.py."""
import sys, struct, hashlib
import numpy as np
from PIL import Image

MAGIC = b"STG1"
KEY = b"stego-key-v1-80ee7fc5"


def keystream(n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def xor(data: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(data, keystream(len(data))))


def bytes_from_bits(bits: np.ndarray) -> bytes:
    n = len(bits) // 8
    bits = bits[: n * 8].reshape(n, 8).astype(np.uint8)
    vals = np.zeros(n, dtype=np.uint8)
    for i in range(8):
        vals = (vals << 1) | bits[:, i]
    return vals.tobytes()


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(1)
    im = Image.open(sys.argv[1])
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)

    hdr = bytes_from_bits(flat[:64] & 1)
    if hdr[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        sys.exit(2)
    length = struct.unpack(">I", hdr[4:8])[0]
    nbits = (8 + length) * 8
    data = bytes_from_bits(flat[:nbits] & 1)
    sys.stdout.write(xor(data[8:8 + length]).decode() + "\n")


if __name__ == "__main__":
    main()
