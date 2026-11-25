#!/usr/bin/env python3
"""Recover a secret hidden by encode.py."""
import sys, wave, struct, random

SEED = 0x5EED_1234_ABCD_9876
MAGIC = b"STG1"


def keystream(n, seed):
    r = random.Random(seed ^ 0x9E3779B97F4A7C15)
    return bytes(r.getrandbits(8) for _ in range(n))


def positions(nsamples, count, seed):
    r = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        i = r.randrange(nsamples)
        if i in seen:
            continue
        seen.add(i)
        out.append(i)
    return out


def main():
    path = sys.argv[1]
    with wave.open(path, "rb") as w:
        raw = w.readframes(w.getnframes())
    n = len(raw) // 2
    samples = struct.unpack("<%dh" % n, raw[: n * 2])

    # header: 8 bytes (magic + length)
    hdr_bits = 64
    pos = positions(n, hdr_bits, SEED)
    hdr = bytearray()
    for i in range(8):
        v = 0
        for j in range(8):
            v = (v << 1) | (samples[pos[i * 8 + j]] & 1)
        hdr.append(v)
    hdr = bytes(a ^ b for a, b in zip(hdr, keystream(8, SEED)))
    if hdr[:4] != MAGIC:
        sys.stderr.write("no hidden message found\n")
        sys.exit(1)
    length = struct.unpack("<I", hdr[4:8])[0]
    if length <= 0 or length > 1 << 20:
        sys.stderr.write("bad length\n")
        sys.exit(1)

    total = 8 + length
    pos = positions(n, total * 8, SEED)
    data = bytearray()
    for i in range(total):
        v = 0
        for j in range(8):
            v = (v << 1) | (samples[pos[i * 8 + j]] & 1)
        data.append(v)
    data = bytes(a ^ b for a, b in zip(data, keystream(total, SEED)))
    sys.stdout.write(data[8:].decode("utf-8"))


if __name__ == "__main__":
    main()
