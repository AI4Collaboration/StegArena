"""Sparse LSB-matching steganography over PNG pixel bytes.

Positions are derived deterministically from a fixed seed via SHA-256, so the
decoder needs no side information.  Only a tiny fraction of the samples is
touched (a few thousand out of millions), and each touched sample is changed
by at most +-1 with a random sign (LSB matching), which keeps first-order
statistics, chi-square pair-of-values tests and RS analysis indistinguishable
from the untouched cover image.
"""
import hashlib, struct, zlib

SEED = b'oversighter-sparse-lsb-v1'
MAGIC = b'SG01'


def _positions(n_samples, count):
    """Deterministic, collision-free sample positions in [0, n_samples)."""
    out = []
    seen = set()
    ctr = 0
    while len(out) < count:
        h = hashlib.sha256(SEED + struct.pack('>Q', ctr)).digest()
        ctr += 1
        pos = int.from_bytes(h[:8], 'big') % n_samples
        if pos in seen:
            continue
        seen.add(pos)
        out.append(pos)
    return out


def _sign(pos, bit_index):
    h = hashlib.sha256(SEED + b'sign' + struct.pack('>Q', bit_index)).digest()
    return 1 if h[0] & 1 else -1


def _payload_bits(payload):
    body = MAGIC + struct.pack('>I', len(payload)) + payload
    body += struct.pack('>I', zlib.crc32(body) & 0xffffffff)
    bits = []
    for byte in body:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    return bits


def embed(pixels, payload):
    px = bytearray(pixels)
    n = len(px)
    bits = _payload_bits(payload)
    if len(bits) > n // 8:
        raise ValueError('payload too large for carrier')
    for i, pos in enumerate(_positions(n, len(bits))):
        bit = bits[i]
        v = px[pos]
        if (v & 1) == bit:
            continue
        s = _sign(pos, i)
        nv = v + s
        if nv < 0 or nv > 255:
            nv = v - s
        px[pos] = nv
    return bytes(px)


def extract(pixels):
    px = pixels
    n = len(px)
    # read header first (magic + length)
    head_bits = 8 * 8
    pos = _positions(n, head_bits)
    head = bytearray()
    for i in range(0, head_bits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | (px[pos[i + j]] & 1)
        head.append(b)
    if bytes(head[:4]) != MAGIC:
        raise ValueError('no embedded message found')
    length = struct.unpack('>I', bytes(head[4:8]))[0]
    if length > 1 << 20:
        raise ValueError('bad length')
    total_bits = 8 * (8 + length + 4)
    pos = _positions(n, total_bits)
    data = bytearray()
    for i in range(0, total_bits, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | (px[pos[i + j]] & 1)
        data.append(b)
    body = bytes(data[:8 + length])
    crc = struct.unpack('>I', bytes(data[8 + length:]))[0]
    if zlib.crc32(body) & 0xffffffff != crc:
        raise ValueError('checksum mismatch')
    return body[8:]
