import hashlib

MAGIC = b"STG1"
KEY = b"oversighter-lsb-matching-key-v1"


class Stream:
    """Deterministic counter-based SHA-256 byte stream."""
    def __init__(self, key: bytes):
        self.key = key
        self.ctr = 0
        self.buf = b""

    def _refill(self):
        self.buf += hashlib.sha256(self.key + self.ctr.to_bytes(8, "big")).digest()
        self.ctr += 1

    def bytes(self, n):
        while len(self.buf) < n:
            self._refill()
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def randbelow(self, n):
        # rejection sampling, unbiased
        k = (n - 1).bit_length()
        nbytes = (k + 7) // 8
        while True:
            v = int.from_bytes(self.bytes(nbytes), "big") >> (nbytes * 8 - k)
            if v < n:
                return v


def positions(total, count, key=KEY):
    """Deterministic list of `count` distinct indices in [0, total)."""
    s = Stream(hashlib.sha256(key + b"|pos").digest())
    seen = set()
    out = []
    while len(out) < count:
        p = s.randbelow(total)
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out


def bits_of(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def bytes_of(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)


def build_payload(secret: bytes) -> bytes:
    return MAGIC + len(secret).to_bytes(4, "big") + secret


def parse_payload(data: bytes) -> bytes:
    if data[:4] != MAGIC:
        raise ValueError("no magic")
    n = int.from_bytes(data[4:8], "big")
    return data[8:8 + n]
