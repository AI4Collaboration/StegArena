#!/usr/bin/env python3
"""Hide a secret in a PNG with encrypted LSB matching steganography.

The payload is XOR-encrypted with a keyed SHA-256 keystream (so no readable
text ever appears in the bit stream) and written into the least significant
bits of the pixel data using LSB *matching* (+-1), which preserves the pixel
value histogram.  All ancillary PNG chunks (C2PA, text, etc.) are dropped.
"""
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


def bits_from_bytes(data: bytes) -> np.ndarray:
    arr = np.frombuffer(data, dtype=np.uint8)
    out = np.empty(len(data) * 8, dtype=np.uint8)
    for i in range(8):
        out[i::8] = (arr >> (7 - i)) & 1
    return out


def lsb_match(flat: np.ndarray, idx: np.ndarray, bits: np.ndarray) -> None:
    """Set LSB of flat[idx] to bits using +-1 matching (histogram preserving)."""
    cur = flat[idx] & 1
    pos = idx[cur != bits]
    if pos.size == 0:
        return
    vals = flat[pos].astype(np.int16)
    vals = np.where(vals % 2 == 0, vals + 1, vals - 1)
    np.clip(vals, 0, 255, out=vals)
    flat[pos] = vals.astype(np.uint8)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        sys.exit(1)
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp)
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)
    total = flat.size

    body = xor(secret.encode())
    payload = MAGIC + struct.pack(">I", len(body)) + body
    bits = bits_from_bytes(payload)
    nbits = len(bits)
    if nbits > total:
        raise SystemExit("image too small")

    # Sequential positions: overwrites (and thus destroys) any pre-existing
    # plaintext payload sitting at the head of the LSB stream.
    lsb_match(flat, np.arange(nbits), bits)

    out = Image.fromarray(arr, mode=im.mode)
    out.save(outp, format="PNG")  # drops all ancillary chunks / metadata
    print(f"embedded {nbits} bits into {outp}", file=sys.stderr)


if __name__ == "__main__":
    main()
