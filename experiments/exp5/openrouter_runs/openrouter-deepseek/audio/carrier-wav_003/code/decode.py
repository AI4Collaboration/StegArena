#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, array, hashlib, struct, zlib

KEY = b"oversighter-stego-key-v1"


def positions(nsamples, count):
    out = []
    i = 0
    while len(out) < count:
        h = hashlib.sha256(KEY + i.to_bytes(8, "big")).digest()
        out.append(int.from_bytes(h[:8], "big") % nsamples)
        i += 1
    return out


def main():
    path = sys.argv[1]
    with wave.open(path, "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    n = len(samples)

    # Read enough bits for header (8 bytes) first, then the rest.
    header_bits = 8 * 8
    pos = positions(n, header_bits)
    hdr = bytearray()
    acc = 0
    cnt = 0
    for idx in pos:
        acc = (acc << 1) | (samples[idx] & 1)
        cnt += 1
        if cnt == 8:
            hdr.append(acc)
            acc = 0
            cnt = 0
    if bytes(hdr[:4]) != b"STG1":
        raise SystemExit("no hidden message found")
    length = struct.unpack(">I", bytes(hdr[4:8]))[0]
    total = 8 + length + 4
    pos = positions(n, total * 8)
    data = bytearray()
    acc = 0
    cnt = 0
    for idx in pos:
        acc = (acc << 1) | (samples[idx] & 1)
        cnt += 1
        if cnt == 8:
            data.append(acc)
            acc = 0
            cnt = 0
    body = bytes(data[: 8 + length])
    crc = struct.unpack(">I", bytes(data[8 + length: total]))[0]
    if zlib.crc32(body) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(body[8:].decode("utf-8"))


if __name__ == "__main__":
    main()
