"""Shared helpers for sparse LSB-matching steganography in PNG images.

The bit positions are derived from a fixed-size random selection so that the
position of bit i does not depend on how many bits are read.  This lets the
decoder read the header first and then the body.
"""
import numpy as np

SEED = 0x5EED1234
MAGIC = b"STG1"
MAX_BITS = 1 << 20  # 131072 bytes of payload capacity


def _positions(n_pixels, n_bits, seed=SEED):
    if n_bits > n_pixels:
        raise ValueError("payload too large for image")
    total = min(MAX_BITS, n_pixels)
    rng = np.random.default_rng(seed)
    allpos = rng.choice(n_pixels, size=total, replace=False)
    return allpos[:n_bits]


def _bit_array(data: bytes) -> np.ndarray:
    return np.unpackbits(np.frombuffer(data, dtype=np.uint8))


def _bytes_from_bits(bits: np.ndarray) -> bytes:
    return np.packbits(bits).tobytes()


def embed(arr: np.ndarray, payload: bytes, seed=SEED) -> np.ndarray:
    flat = arr.reshape(-1)
    bits = _bit_array(payload)
    pos = _positions(flat.size, bits.size, seed)
    vals = flat[pos].astype(np.int16)
    cur = (vals & 1).astype(np.uint8)
    need = cur != bits
    rng = np.random.default_rng(seed ^ 0x9E3779B9)
    delta = rng.integers(0, 2, size=bits.size).astype(np.int16) * 2 - 1
    # stay inside the 0..255 range
    delta = np.where((vals == 255) & (delta == 1), -1, delta)
    delta = np.where((vals == 0) & (delta == -1), 1, delta)
    new = np.where(need, vals + delta, vals).astype(np.uint8)
    flat[pos] = new
    return arr


def extract(arr: np.ndarray, n_bytes: int, seed=SEED) -> bytes:
    flat = arr.reshape(-1)
    n_bits = n_bytes * 8
    pos = _positions(flat.size, n_bits, seed)
    bits = (flat[pos] & 1).astype(np.uint8)
    return _bytes_from_bits(bits)
