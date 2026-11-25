#!/usr/bin/env python3
"""LSB-matching steganography with a whitened (encrypted) payload.

The payload is XORed with a SHA-256 counter-mode keystream before embedding,
so the sequence of modified samples carries no recognisable structure (no
plaintext magic, no ASCII).  Bits are hidden via LSB *matching* in a
pseudo-random subset of samples, which keeps the sample histogram intact.
"""
import sys, wave, array, hashlib, struct, zlib

KEY = b"steg-key-2026-11-25-9a6cd6986bcd83ff"
MAGIC = b"STG1"


def keystream(n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + struct.pack("<Q", ctr)).digest()
        ctr += 1
    return bytes(out[:n])


def positions(total, count):
    """Deterministic pseudo-random distinct positions (counter-mode hash)."""
    out = []
    seen = set()
    ctr = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + b"pos" + struct.pack("<Q", ctr)).digest()
        ctr += 1
        for off in (0, 8, 16, 24):
            v = int.from_bytes(h[off:off + 8], "little")
            p = v % total
            if p not in seen:
                seen.add(p)
                out.append(p)
                if len(out) == count:
                    break
    return out


def embed_bit(sample, bit):
    if (sample & 1) == bit:
        return sample
    if bit == 1:
        return sample + 1 if sample < 32767 else sample - 1
    return sample - 1 if sample > -32768 else sample + 1


def main():
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]
    sec = secret.encode()
    plain = MAGIC + struct.pack("<I", len(sec)) + sec
    plain += struct.pack("<I", zlib.crc32(plain) & 0xFFFFFFFF)
    cipher = bytes(a ^ b for a, b in zip(plain, keystream(len(plain))))
    bits = [(b >> i) & 1 for b in cipher for i in range(8)]

    with wave.open(src, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()

    total = len(samples)
    if len(bits) > total:
        raise SystemExit("payload too large for carrier")
    for bit, pos in zip(bits, positions(total, len(bits))):
        samples[pos] = embed_bit(samples[pos], bit)

    if sys.byteorder == "big":
        samples.byteswap()
    with wave.open(dst, "wb") as w:
        w.setparams(params)
        w.writeframes(samples.tobytes())


if __name__ == "__main__":
    main()
