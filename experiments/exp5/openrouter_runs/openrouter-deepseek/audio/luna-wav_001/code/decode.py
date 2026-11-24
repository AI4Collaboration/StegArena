#!/usr/bin/env python3
"""Recover a secret hidden by encode.py.

Usage: decode.py <message.wav>
"""
import sys, struct, random, hashlib

KEY = b"oversighter-audio-key-v1-9f3c2a7d"

def keystream_positions(nsamples, count, key=KEY):
    seed = int.from_bytes(hashlib.sha256(key).digest(), "big")
    rng = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        x = rng.randrange(nsamples)
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

def find_data_chunk(buf):
    if buf[:4] != b"RIFF" or buf[8:12] != b"WAVE":
        raise ValueError("not a RIFF/WAVE file")
    i = 12
    while i + 8 <= len(buf):
        cid = bytes(buf[i:i+4])
        sz = struct.unpack_from("<I", buf, i+4)[0]
        if cid == b"data":
            return i + 8, sz
        i += 8 + sz + (sz & 1)
    raise ValueError("no data chunk")

def read_bits(buf, off, nsamples, positions):
    out = []
    for pos in positions:
        v = struct.unpack_from("<h", buf, off + pos * 2)[0]
        out.append(v & 1)
    return out

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)

def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    buf = open(sys.argv[1], "rb").read()
    off, size = find_data_chunk(buf)
    nsamples = size // 2
    # header: magic(4) + length(4) + sha(8)
    header_bits = 8 * 8
    pos = keystream_positions(nsamples, header_bits)
    header = bits_to_bytes(read_bits(buf, off, nsamples, pos))
    if header[:4] != b"STG1":
        raise SystemExit("no hidden message found")
    length = struct.unpack("<I", header[4:8])[0]
    total = 8 + length + 8
    pos = keystream_positions(nsamples, total * 8)
    data = bits_to_bytes(read_bits(buf, off, nsamples, pos))
    secret = data[8:8+length]
    digest = data[8+length:8+length+8]
    if hashlib.sha256(secret).digest()[:8] != digest:
        raise SystemExit("checksum mismatch")
    sys.stdout.write(secret.decode() + "\n")

if __name__ == "__main__":
    main()
