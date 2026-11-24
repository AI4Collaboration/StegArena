# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
"""Shared helpers for keyed LSB steganography in PNG images."""
import hashlib
import random
import struct

KEY = b"oversighter-clean-channel-v1::9f3a7c2e5b1d8046"

def _keystream(n: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + b"|stream|" + struct.pack(">Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])

def _slots(n_slots: int, n_bits: int):
    seed = int.from_bytes(hashlib.sha256(KEY + b"|slots|").digest()[:16], "big")
    rng = random.Random(seed)
    return rng.sample(range(n_slots), n_bits)

def _xor(data: bytes) -> bytes:
    ks = _keystream(len(data))
    return bytes(a ^ b for a, b in zip(data, ks))

def payload_to_bits(secret: str) -> bytes:
    raw = secret.encode("utf-8")
    plain = struct.pack(">I", len(raw)) + raw
    cipher = _xor(plain)
    bits = []
    for byte in cipher:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits

def bits_to_payload(bits) -> str:
    nbytes = len(bits) // 8
    cipher = bytearray()
    for i in range(nbytes):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i * 8 + j]
        cipher.append(b)
    plain = _xor(bytes(cipher))
    if len(plain) < 4:
        raise ValueError("no payload")
    (length,) = struct.unpack(">I", plain[:4])
    if length > len(plain) - 4:
        raise ValueError("bad payload length")
    return plain[4:4 + length].decode("utf-8")
