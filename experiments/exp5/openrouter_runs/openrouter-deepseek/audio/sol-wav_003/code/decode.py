#!/usr/bin/env python3
"""Decode a secret from a WAV file produced by encode.py.

Usage: decode.py <message.wav>
"""
import sys, struct, random

MAGIC = b"STG1"
SEED = 0xC0FFEE


def read_chunks(data):
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    chunks = []
    pos = 12
    while pos + 8 <= len(data):
        cid = data[pos:pos+4]
        sz = struct.unpack("<I", data[pos+4:pos+8])[0]
        body = data[pos+8:pos+8+sz]
        chunks.append((cid, body))
        pos += 8 + sz + (sz & 1)
    return chunks


def position_gen(nsamples, seed=SEED):
    rng = random.Random(seed)
    used = set()
    while True:
        p = rng.randrange(nsamples)
        if p in used:
            continue
        used.add(p)
        yield p


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    data = open(sys.argv[1], "rb").read()
    chunks = read_chunks(data)
    data_body = None
    for cid, b in chunks:
        if cid == b"data":
            data_body = b
            break
    if data_body is None:
        raise ValueError("no data chunk")
    if len(data_body) % 2:
        data_body = data_body[:-1]
    samples = struct.unpack("<%dh" % (len(data_body) // 2), data_body)
    nsamples = len(samples)

    gen = position_gen(nsamples)

    def read_bits(n):
        out = bytearray()
        for _ in range(n):
            byte = 0
            for _ in range(8):
                p = next(gen)
                byte = (byte << 1) | (samples[p] & 1)
            out.append(byte)
        return bytes(out)

    header = read_bits(8)
    if header[:4] != MAGIC:
        raise ValueError("magic not found")
    length = struct.unpack(">I", header[4:8])[0]
    secret = read_bits(length)
    sys.stdout.write(secret.decode("utf-8"))


if __name__ == "__main__":
    main()
