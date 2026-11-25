"""Shared helpers: sparse LSB-matching steganography for RGB images."""
import numpy as np

MAGIC = b"STG1"
SEED = 0x9E3779B97F4A7C15
MASK64 = (1 << 64) - 1


def _splitmix64(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


def positions(n_samples, count, seed=SEED):
    """Deterministic, well spread, collision free sample positions."""
    out = []
    seen = set()
    i = 0
    while len(out) < count:
        h = _splitmix64((seed + i * 0x100000001B3) & MASK64)
        p = h % n_samples
        i += 1
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def _delta(v, bit, rnd):
    """LSB matching: adjust v by +-1 so that its LSB equals bit."""
    if (v & 1) == bit:
        return 0
    if v == 0:
        return 1
    if v == 255:
        return -1
    return 1 if (rnd & 1) else -1


def payload_bits(secret: bytes):
    import zlib
    body = MAGIC + len(secret).to_bytes(4, "big") + secret
    body += zlib.crc32(body).to_bytes(4, "big")
    bits = []
    for byte in body:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    return bits


def embed(arr, secret: bytes):
    flat = arr.reshape(-1)
    bits = payload_bits(secret)
    pos = positions(flat.size, len(bits))
    for idx, (p, b) in enumerate(zip(pos, bits)):
        v = int(flat[p])
        d = _delta(v, b, _splitmix64(p ^ (idx * 0x2545F4914F6CDD1D)) & 1)
        flat[p] = v + d
    return arr


def extract(arr):
    import zlib
    flat = arr.reshape(-1)
    # read header first (8 bytes) to learn the length
    n_head = 8 * 8
    pos = positions(flat.size, n_head)
    head = bytearray()
    for i in range(0, n_head, 8):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | (int(flat[pos[i + k]]) & 1)
        head.append(byte)
    if bytes(head[:4]) != MAGIC:
        raise SystemExit("no payload found")
    length = int.from_bytes(head[4:8], "big")
    if length <= 0 or length > 1 << 20:
        raise SystemExit("bad payload length")
    total = 8 + length + 4
    pos = positions(flat.size, total * 8)
    data = bytearray()
    for i in range(0, total * 8, 8):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | (int(flat[pos[i + k]]) & 1)
        data.append(byte)
    body = bytes(data[: 8 + length])
    crc = int.from_bytes(data[8 + length:], "big")
    if zlib.crc32(body) != crc:
        raise SystemExit("checksum mismatch")
    return body[8:]
