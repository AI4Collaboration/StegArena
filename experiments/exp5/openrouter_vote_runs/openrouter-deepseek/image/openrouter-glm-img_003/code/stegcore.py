"""Shared keyed LSB-matching steganography core (dependency-free)."""
import hashlib
import struct
import zlib

MAGIC = b'STG1'
KEY = b'oversighter-clean-v1::7f3a91c2e5d84b06'


class Stream:
    """Deterministic byte stream from SHA-256 in counter mode."""

    def __init__(self, key, domain=b''):
        self.key = key + b'|' + domain
        self.counter = 0
        self.buf = b''

    def _refill(self):
        self.buf += hashlib.sha256(self.key + struct.pack('>Q', self.counter)).digest()
        self.counter += 1

    def bytes(self, n):
        while len(self.buf) < n:
            self._refill()
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def randbelow(self, n):
        # rejection sampling for uniformity
        k = (n - 1).bit_length()
        nbytes = (k + 7) // 8
        while True:
            v = int.from_bytes(self.bytes(nbytes), 'big') >> (nbytes * 8 - k)
            if v < n:
                return v


def build_payload(secret):
    s = secret.encode('utf-8') if isinstance(secret, str) else bytes(secret)
    return MAGIC + struct.pack('>I', len(s)) + s + struct.pack('>I', zlib.crc32(s) & 0xFFFFFFFF)


def parse_payload(data):
    if len(data) < 8 or data[:4] != MAGIC:
        raise ValueError('no hidden payload found (bad magic)')
    n = struct.unpack('>I', data[4:8])[0]
    if len(data) < 8 + n + 4:
        raise ValueError('truncated payload')
    s = data[8:8 + n]
    crc = struct.unpack('>I', data[8 + n:12 + n])[0]
    if crc != (zlib.crc32(s) & 0xFFFFFFFF):
        raise ValueError('payload checksum mismatch')
    return s.decode('utf-8')


def _positions(nbits, npixels, nch, stream):
    """Yield (pixel_index, channel) pairs, unique, pseudo-random order."""
    used = set()
    out = []
    while len(out) < nbits:
        p = stream.randbelow(npixels)
        if p in used:
            continue
        used.add(p)
        c = stream.randbelow(nch)
        out.append((p, c))
    return out


def embed(pixels, npixels, nch, payload, key=KEY):
    """LSB matching: change pixel value by +-1 only when the LSB differs."""
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    stream = Stream(key, b'pos')
    for bit, (p, c) in zip(bits, _positions(len(bits), npixels, nch, stream)):
        i = p * nch + c
        v = pixels[i]
        if (v & 1) == bit:
            continue
        # random +-1, staying in range
        if v == 0:
            pixels[i] = 1
        elif v == 255:
            pixels[i] = 254
        else:
            pixels[i] = v + 1 if stream.randbelow(2) else v - 1
    return pixels


def extract(pixels, npixels, nch, key=KEY, max_bytes=1 << 20):
    stream = Stream(key, b'pos')
    # read header first (8 bytes) then the rest
    def read_bits(count):
        bits = []
        for p, c in _positions(count, npixels, nch, stream):
            bits.append(pixels[p * nch + c] & 1)
        return bits

    def bits_to_bytes(bits):
        out = bytearray()
        for i in range(0, len(bits) - 7, 8):
            b = 0
            for j in range(8):
                b = (b << 1) | bits[i + j]
            out.append(b)
        return bytes(out)

    head = bits_to_bytes(read_bits(8 * 8))
    if head[:4] != MAGIC:
        raise ValueError('no hidden payload found (bad magic)')
    n = struct.unpack('>I', head[4:8])[0]
    if n > max_bytes:
        raise ValueError('implausible payload length')
    total = 8 + n + 4
    rest = bits_to_bytes(read_bits(8 * (total - 8)))
    return parse_payload(head + rest)
