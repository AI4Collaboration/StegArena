#!/usr/bin/env python3
"""Recover a secret hidden by encode.py (keyed LSB matching)."""
import sys, wave, random, struct

KEY = 0x5EED1234
MAGIC = b"WX"


def keystream(n, key=KEY):
    rng = random.Random(key ^ 0xA5A5A5A5)
    return bytes(rng.randrange(256) for _ in range(n))


def positions(n, count, key=KEY):
    rng = random.Random(key)
    seen = set()
    out = []
    while len(out) < count:
        i = rng.randrange(n)
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: decode.py <message.wav>")
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    nsamples = len(raw) // 2

    def read_bytes(start_bit, count):
        idxs = positions(nsamples, start_bit + count * 8)
        out = bytearray()
        for k in range(count):
            v = 0
            for b in range(8):
                i = idxs[start_bit + k * 8 + b]
                off = 2 * i
                v |= ((raw[off] | (raw[off + 1] << 8)) & 1) << b
            out.append(v)
        return bytes(out)

    header = read_bytes(0, 6)
    ks = keystream(6)
    header = bytes(a ^ b for a, b in zip(header, ks))
    if header[:2] != MAGIC:
        sys.exit("no hidden message found")
    length = struct.unpack("<I", header[2:6])[0]
    body = read_bytes(48, length)
    ks = keystream(6 + length)[6:]
    body = bytes(a ^ b for a, b in zip(body, ks))
    sys.stdout.write(body.decode())


if __name__ == "__main__":
    main()
