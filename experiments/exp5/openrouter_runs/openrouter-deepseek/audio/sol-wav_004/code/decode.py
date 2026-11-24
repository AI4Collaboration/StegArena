#!/usr/bin/env python3
"""Decode a secret from a WAV file produced by encode.py.

Usage: decode.py <message.wav>
"""
import sys, wave, array, random, struct

MAGIC = b"STG2"
POS_SEED = 0x5EED1234
KEY_SEED = 0xC0FFEE42


def keystream(n, seed=KEY_SEED):
    r = random.Random(seed)
    return bytes(r.getrandbits(8) for _ in range(n))


def positions(count, nsamples, seed=POS_SEED):
    r = random.Random(seed)
    seen = set()
    out = []
    while len(out) < count:
        p = r.randrange(nsamples)
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def read_bits(samples, pos):
    return [samples[p] & 1 for p in pos]


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        return 2
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder == "big":
        samples.byteswap()
    n = len(samples)

    hdr_bits = read_bits(samples, positions(64, n))
    hdr = bytearray()
    for i in range(0, 64, 8):
        v = 0
        for b in hdr_bits[i:i + 8]:
            v = (v << 1) | b
        hdr.append(v)
    hdr = bytes(a ^ b for a, b in zip(hdr, keystream(8)))
    if hdr[:4] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        return 1
    length = struct.unpack(">I", hdr[4:8])[0]
    if length > 10_000_000:
        print("invalid length", file=sys.stderr)
        return 1

    total = 8 + length
    bits = read_bits(samples, positions(total * 8, n))
    data = bytearray()
    for i in range(0, total * 8, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        data.append(v)
    data = bytes(a ^ b for a, b in zip(data, keystream(total)))
    sys.stdout.write(data[8:].decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
