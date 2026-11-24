"""Shared helpers: deterministic keyed PRNG, permutation, payload crypto."""
import hashlib

KEY = b"oversighter/2024/sparse-lsb-matching/v1"

MASK64 = (1 << 64) - 1


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & MASK64
    z = x
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & MASK64
    return z ^ (z >> 31)


class Stream:
    """Deterministic byte stream (SHA-256 in counter mode)."""

    def __init__(self, key, label=b""):
        self.key = key
        self.label = label
        self.ctr = 0
        self.buf = b""

    def bytes(self, n):
        while len(self.buf) < n:
            self.buf += hashlib.sha256(
                self.key + self.label + self.ctr.to_bytes(8, "big")
            ).digest()
            self.ctr += 1
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def bit(self):
        return self.bytes(1)[0] & 1


def _round_fn(r, x):
    return _splitmix((r << 32) ^ (x + 0x1234567)) & 0x7FF  # 11-bit output


def _feistel(x):
    """4-round Feistel permutation on 23-bit integers."""
    left = (x >> 12) & 0x7FF   # 11 bits
    right = x & 0xFFF          # 12 bits
    for r in range(4):
        f = _round_fn(r, right)
        left, right = right, left ^ f
    return ((left & 0x7FF) << 12) | (right & 0xFFF)


def permuted_positions(n, count, seed_label=b"pos"):
    """Yield `count` distinct pseudo-random positions in [0, n)."""
    x = 0
    produced = 0
    while produced < count:
        x = _feistel(x)
        while x >= n:
            x = _feistel(x)
        yield x
        produced += 1


def keystream(n, label=b"enc"):
    return Stream(KEY, label).bytes(n)


def xor(data, label=b"enc"):
    ks = keystream(len(data), label)
    return bytes(a ^ b for a, b in zip(data, ks))
