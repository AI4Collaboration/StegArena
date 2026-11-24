"""Shared helpers: keyed permutation, stream cipher, LSB utilities."""
import hashlib

MASK32 = (1 << 32) - 1
KEY = hashlib.sha256(b"quiet-channel::v1::9f2c").digest()
MAGIC = b"QK1"


class Stream:
    """SHA-256 based keystream generator."""

    def __init__(self, key, nonce=b""):
        self.key = key
        self.nonce = nonce
        self.ctr = 0
        self.buf = b""

    def bytes(self, n):
        while len(self.buf) < n:
            self.buf += hashlib.sha256(
                self.key + self.nonce + self.ctr.to_bytes(8, "big")).digest()
            self.ctr += 1
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def bit(self):
        if not self.buf:
            self.buf = self.bytes(32)
        b = self.buf[0]
        self.buf = self.buf[1:]
        return b & 1


def xor(data, key, nonce=b""):
    ks = Stream(key, nonce).bytes(len(data))
    return bytes(a ^ b for a, b in zip(data, ks))


# ---- keyed pseudo-random permutation over [0, n) via Feistel + cycle walking ----

def _f(r, k):
    x = (r + k) & MASK32
    x ^= x >> 16
    x = (x * 0x7FEB352D) & MASK32
    x ^= x >> 15
    x = (x * 0x846CA68B) & MASK32
    x ^= x >> 16
    return x & MASK32


class Perm:
    """Bijection on [0, 2**bits) restricted to [0, n) by cycle walking."""

    def __init__(self, n, key=KEY):
        self.n = n
        bits = max(2, (n - 1).bit_length())
        self.bits = bits
        self.half = bits // 2
        self.rhalf = bits - self.half
        self.mask = (1 << bits) - 1
        self.k = [int.from_bytes(hashlib.sha256(key + bytes([i])).digest()[:4], "big")
                  for i in range(8)]

    def _enc(self, x):
        L = x >> self.rhalf
        R = x & ((1 << self.rhalf) - 1)
        for rnd in range(8):
            L, R = R, L ^ (_f(R, self.k[rnd]) & ((1 << self.half) - 1))
        return ((L << self.rhalf) | R) & self.mask

    def __call__(self, i):
        x = i
        while True:
            x = self._enc(x)
            if x < self.n:
                return x


def set_lsb(v, bit, rng):
    if (v & 1) == bit:
        return v
    if v == 0:
        return 1
    if v == 255:
        return 254
    return v + 1 if (rng.next() & 1) else v - 1


class SplitMix:
    def __init__(self, seed):
        self.s = seed & ((1 << 64) - 1)

    def next(self):
        self.s = (self.s + 0x9E3779B97F4A7C15) & ((1 << 64) - 1)
        z = self.s
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & ((1 << 64) - 1)
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & ((1 << 64) - 1)
        return (z ^ (z >> 31)) & ((1 << 64) - 1)
