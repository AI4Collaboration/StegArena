#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, os, struct, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from array import array
from stegolib import keystream, positions, parse_wav

MAGIC = b"STG1"


def main():
    data = open(sys.argv[1], "rb").read()
    off, sz = parse_wav(data)
    n = sz // 2
    samples = array("h")
    samples.frombytes(data[off:off + n * 2])
    if sys.byteorder == "big":
        samples.byteswap()

    # read header bits first (magic + length)
    hdr_bits = 8 * 8
    pos = positions(b"pos", hdr_bits, n)
    hdr = bytearray()
    for i in range(0, hdr_bits, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | (samples[pos[i + j]] & 1)
        hdr.append(v)
    hdr = bytes(a ^ b for a, b in zip(hdr, keystream(b"data", len(hdr))))
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    length = struct.unpack(">I", hdr[4:8])[0]
    total = 8 + length + 4
    pos = positions(b"pos", total * 8, n)
    raw = bytearray()
    for i in range(0, total * 8, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | (samples[pos[i + j]] & 1)
        raw.append(v)
    raw = bytes(a ^ b for a, b in zip(raw, keystream(b"data", len(raw))))
    payload = raw[:8 + length]
    crc = struct.unpack(">I", raw[8 + length:8 + length + 4])[0]
    if crc != (zlib.crc32(payload) & 0xFFFFFFFF):
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload[8:].decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
