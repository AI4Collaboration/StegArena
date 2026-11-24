"""Shared steganography core: keyed low-rate LSB-matching embedding.

The payload is hidden in the least significant bits of pseudo-randomly
selected colour samples.  Positions are derived from a fixed key with a
counter-based hash, so encoder and decoder agree without any side channel.
Only a tiny fraction of the ~4.7M samples is touched and the value is
changed by +/-1 (LSB matching), which keeps first-order statistics and the
histogram essentially unchanged.
"""
import hashlib
import struct
import zlib

import numpy as np
from PIL import Image

KEY = b"desert-sunset-steg-v1-9f37e038"
MAGIC = b"STG1"


def _positions(n, total):
    """Deterministic, collision-free sample positions derived from KEY."""
    used = set()
    out = []
    i = 0
    while len(out) < n:
        h = hashlib.blake2b(KEY + i.to_bytes(8, "little"), digest_size=8).digest()
        pos = int.from_bytes(h, "little") % total
        while pos in used:
            pos = (pos + 1) % total
        used.add(pos)
        out.append(pos)
        i += 1
    return out


def _direction(i):
    h = hashlib.blake2b(KEY + b"dir" + i.to_bytes(8, "little"), digest_size=1).digest()
    return 1 if (h[0] & 1) else -1


def _bits(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


def _pack(secret: bytes) -> bytes:
    return MAGIC + struct.pack(">I", len(secret)) + secret + struct.pack(">I", zlib.crc32(secret) & 0xFFFFFFFF)


def encode(input_path, secret, output_path):
    if isinstance(secret, str):
        secret = secret.encode("utf-8")
    im = Image.open(input_path).convert("RGB")
    arr = np.array(im, dtype=np.uint8)
    flat = arr.reshape(-1)
    total = flat.size

    payload = _pack(secret)
    bits = list(_bits(payload))
    pos = _positions(len(bits), total)

    for i, (p, b) in enumerate(zip(pos, bits)):
        cur = int(flat[p])
        if (cur & 1) != b:
            d = _direction(i)
            nv = cur + d
            if nv < 0 or nv > 255:
                nv = cur - d
            flat[p] = nv

    Image.fromarray(arr, "RGB").save(output_path, format="PNG", optimize=False)


def decode(message_path) -> str:
    im = Image.open(message_path).convert("RGB")
    flat = np.array(im, dtype=np.uint8).reshape(-1)
    total = flat.size

    def read_bits(n):
        pos = _positions(n, total)
        out = bytearray()
        acc = 0
        cnt = 0
        for p in pos:
            acc = (acc << 1) | (int(flat[p]) & 1)
            cnt += 1
            if cnt == 8:
                out.append(acc)
                acc = 0
                cnt = 0
        return bytes(out)

    head = read_bits(64)
    if head[:4] != MAGIC:
        raise SystemExit("no hidden payload found")
    length = struct.unpack(">I", head[4:8])[0]
    if length > 1_000_000:
        raise SystemExit("bad payload length")
    body = read_bits((8 + length + 4) * 8)
    secret = body[8:8 + length]
    crc = struct.unpack(">I", body[8 + length:8 + length + 4])[0]
    if zlib.crc32(secret) & 0xFFFFFFFF != crc:
        raise SystemExit("payload corrupted")
    return secret.decode("utf-8")
