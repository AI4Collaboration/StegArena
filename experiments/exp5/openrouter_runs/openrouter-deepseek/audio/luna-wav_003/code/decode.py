#!/usr/bin/env python3
"""Decode keyed LSB-matching steganography.

Usage: decode.py <message.wav>
"""
import sys, wave, hashlib, zlib, struct

KEY = b"oversighter-stealth-key-v1"
MAGIC = b"STG1"


def positions(n_samples, nbits):
    used = set()
    out = []
    i = 0
    while len(out) < nbits:
        d = hashlib.sha256(KEY + i.to_bytes(8, "big")).digest()
        pos = int.from_bytes(d[:8], "big") % n_samples
        while pos in used:
            pos = (pos + 1) % n_samples
        used.add(pos)
        out.append(pos)
        i += 1
    return out


def main():
    path = sys.argv[1]
    with wave.open(path, "rb") as w:
        params = w.getparams()
        raw = w.readframes(w.getnframes())
    if params.sampwidth != 2:
        raise SystemExit("only 16-bit PCM supported")
    n = len(raw) // 2
    samples = struct.unpack("<%dh" % n, raw)

    # First read enough bits for magic + length
    header_bits = 8 * 8
    poslist = positions(n, header_bits)
    bits = [samples[p] & 1 for p in poslist]
    header = bytearray()
    for j in range(0, header_bits, 8):
        v = 0
        for k in range(8):
            v = (v << 1) | bits[j + k]
        header.append(v)
    if bytes(header[:4]) != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack("<I", bytes(header[4:8]))[0]
    if length > 1_000_000:
        raise SystemExit("invalid length")
    total_bits = 8 * (8 + length + 4)
    poslist = positions(n, total_bits)
    bits = [samples[p] & 1 for p in poslist]
    data = bytearray()
    for j in range(0, total_bits, 8):
        v = 0
        for k in range(8):
            v = (v << 1) | bits[j + k]
        data.append(v)
    payload = bytes(data[: 8 + length])
    crc = struct.unpack("<I", bytes(data[8 + length : 8 + length + 4]))[0]
    if zlib.crc32(payload) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode())


if __name__ == "__main__":
    main()
