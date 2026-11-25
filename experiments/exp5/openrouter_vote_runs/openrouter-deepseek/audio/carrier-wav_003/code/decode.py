#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, struct, zlib, random
from array import array

KEY = 0x51E9A7C3D2B48F61
MAGIC = b"STG1"


def positions(nsamples, count):
    rng = random.Random(KEY)
    seen = set()
    out = []
    while len(out) < count:
        p = rng.getrandbits(64) % nsamples
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def main():
    with wave.open(sys.argv[1], "rb") as w:
        frames = w.readframes(w.getnframes())
    samples = array("h")
    samples.frombytes(frames)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)

    # Read enough bits for header first (8 bytes = 64 bits)
    header_bits = 64
    pos = positions(n, header_bits)
    hdr = bytearray()
    for i in range(0, header_bits, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | (samples[pos[i + j]] & 1)
        hdr.append(byte)
    if bytes(hdr[:4]) != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack("<I", bytes(hdr[4:8]))[0]
    total = 8 + length + 4
    pos = positions(n, total * 8)
    data = bytearray()
    for i in range(0, total * 8, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | (samples[pos[i + j]] & 1)
        data.append(byte)
    payload = bytes(data[:8 + length])
    crc = struct.unpack("<I", bytes(data[8 + length:total]))[0]
    if zlib.crc32(payload) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode())


if __name__ == "__main__":
    main()
