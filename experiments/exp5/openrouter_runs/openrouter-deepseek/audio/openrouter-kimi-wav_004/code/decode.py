#!/usr/bin/env python3
"""Recover a secret embedded by encode.py (sparse LSB matching)."""
import sys, struct, random, zlib

MAGIC = b"STG1"
SEED = 0x5EED1234
REP = 3


def find_data_chunk(buf):
    assert buf[:4] == b"RIFF" and buf[8:12] == b"WAVE", "not a RIFF/WAVE file"
    i = 12
    while i + 8 <= len(buf):
        cid = buf[i:i + 4]
        sz = struct.unpack("<I", buf[i + 4:i + 8])[0]
        if cid == b"data":
            return i + 8, sz
        i += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")


def pos_stream(nsamples):
    rng = random.Random(SEED)
    seen = set()
    while True:
        p = rng.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        yield p


def main():
    buf = open(sys.argv[1], "rb").read()
    off, size = find_data_chunk(buf)
    nsamples = size // 2
    gen = pos_stream(nsamples)

    def read_bits(nbits):
        out = []
        for _ in range(nbits):
            votes = 0
            for _ in range(REP):
                p = next(gen)
                v = struct.unpack_from("<h", buf, off + 2 * p)[0]
                votes += v & 1
            out.append(1 if votes * 2 > REP else 0)
        return out

    def bits_to_bytes(bits):
        return bytes(int("".join(map(str, bits[i:i + 8])), 2)
                     for i in range(0, len(bits), 8))

    hdr = bits_to_bytes(read_bits((4 + 2) * 8))
    if hdr[:4] != MAGIC:
        raise SystemExit("no embedded message found")
    ln = struct.unpack("<H", hdr[4:6])[0]
    body = bits_to_bytes(read_bits((ln + 4) * 8))
    payload = body[:ln]
    crc = struct.unpack("<I", body[ln:ln + 4])[0]
    if zlib.crc32(MAGIC + hdr[4:6] + payload) & 0xFFFFFFFF != crc:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
