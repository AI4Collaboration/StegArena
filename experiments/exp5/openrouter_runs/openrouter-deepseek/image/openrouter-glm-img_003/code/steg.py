"""Sparse LSB-matching steganography spread pseudorandomly over all channels."""
import struct, zlib

MAGIC = b'STG1'
KEY = 0x9E3779B97F4A7C15
REP = 3

class XorShift64:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFFFFFFFFFF or 0x123456789ABCDEF
    def next(self):
        x = self.s
        x ^= (x << 13) & 0xFFFFFFFFFFFFFFFF
        x ^= x >> 7
        x ^= (x << 17) & 0xFFFFFFFFFFFFFFFF
        self.s = x
        return x

def positions(n, k, seed=KEY):
    """Deterministic list of k distinct indices in [0, n)."""
    rng = XorShift64(seed)
    seen = set()
    out = []
    while len(out) < k:
        v = rng.next() % n
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out

def payload_bits(secret):
    data = secret.encode('utf-8') if isinstance(secret, str) else secret
    blob = MAGIC + struct.pack('>I', len(data)) + data + struct.pack('>I', zlib.crc32(data) & 0xffffffff)
    bits = []
    for byte in blob:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits

def embed(pixels, secret):
    bits = payload_bits(secret)
    need = len(bits) * REP
    n = len(pixels)
    if need > n:
        raise ValueError('image too small')
    pos = positions(n, need)
    rng = XorShift64(KEY ^ 0xDEADBEEFCAFEF00D)
    for j, idx in enumerate(pos):
        bit = bits[j // REP]
        v = pixels[idx]
        if (v & 1) != bit:
            if v == 0:
                pixels[idx] = 1
            elif v == 255:
                pixels[idx] = 254
            else:
                pixels[idx] = v + 1 if (rng.next() & 1) else v - 1
    return pixels

def extract(pixels):
    n = len(pixels)
    # read enough bits for header first
    hdr_bits = 8 * 8  # magic(4) + length(4)
    need = hdr_bits * REP
    pos = positions(n, need)
    bits = []
    for i in range(hdr_bits):
        votes = 0
        for r in range(REP):
            votes += pixels[pos[i * REP + r]] & 1
        bits.append(1 if votes * 2 > REP else 0)
    blob = bytearray()
    for i in range(0, hdr_bits, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        blob.append(b)
    if bytes(blob[:4]) != MAGIC:
        raise ValueError('no hidden payload found')
    length = struct.unpack('>I', bytes(blob[4:8]))[0]
    total_bits = (8 + length + 4) * 8
    need = total_bits * REP
    pos = positions(n, need)
    bits = []
    for i in range(total_bits):
        votes = 0
        for r in range(REP):
            votes += pixels[pos[i * REP + r]] & 1
        bits.append(1 if votes * 2 > REP else 0)
    blob = bytearray()
    for i in range(0, total_bits, 8):
        b = 0
        for k in range(8):
            b = (b << 1) | bits[i + k]
        blob.append(b)
    data = bytes(blob[8:8 + length])
    crc = struct.unpack('>I', bytes(blob[8 + length:12 + length]))[0]
    if crc != (zlib.crc32(data) & 0xffffffff):
        raise ValueError('CRC mismatch')
    return data.decode('utf-8')
