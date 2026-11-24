#!/usr/bin/env python3
"""Extract a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, struct, zlib
from array import array

MAGIC = b"STG1"
THRESH = 200


def find_data_chunk(buf):
    if buf[:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    i = 12
    n = len(buf)
    while i + 8 <= n:
        cid = buf[i:i+4]
        sz = struct.unpack("<I", buf[i+4:i+8])[0]
        body = i + 8
        if cid == b"data":
            return body, sz
        i = body + sz + (sz & 1)
    raise ValueError("no data chunk")


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    buf = open(sys.argv[1], "rb").read()
    off, size = find_data_chunk(buf)
    samples = array("h")
    samples.frombytes(buf[off:off+size])
    if sys.byteorder != "little":
        samples.byteswap()

    def bit_iter():
        for v in samples:
            if v >= THRESH or v <= -THRESH:
                yield v & 1

    it = bit_iter()
    def read_bytes(n):
        out = bytearray()
        for _ in range(n):
            b = 0
            for k in range(8):
                b |= next(it) << k
            out.append(b)
        return bytes(out)

    hdr = read_bytes(12)
    if hdr[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    length, crc = struct.unpack("<II", hdr[4:])
    payload = read_bytes(length)
    if (zlib.crc32(payload) & 0xFFFFFFFF) != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload.decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
