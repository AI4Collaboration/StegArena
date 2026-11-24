"""Shared helpers for the keyed LSB-matching stego channel."""
import hashlib
import random

KEY = b"nordic-fjord-2024::covert-channel::v1"
MAGIC = b"STG1"


def _seed(tag=b""):
    return int.from_bytes(hashlib.sha256(KEY + tag).digest(), "big")


def positions(n_channels, count):
    """Deterministic pseudo-random set of channel indices (keyed)."""
    r = random.Random(_seed(b"pos"))
    return r.sample(range(n_channels), count)


def match_rng():
    return random.Random(_seed(b"match"))


def bytes_to_bits(data):
    out = []
    for byte in data:
        for i in range(7, -1, -1):
            out.append((byte >> i) & 1)
    return out


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)
