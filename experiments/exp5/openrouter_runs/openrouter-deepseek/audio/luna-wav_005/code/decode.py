#!/usr/bin/env python3
"""Decode a secret from a WAV file produced by encode.py.

Usage: decode.py <message.wav>
"""
import sys, array, hashlib, zlib, wave

MAGIC = b"OVS1"
SEED = b"oversighter-lsb-v1"
T = 2


def load_wav(path):
    w = wave.open(path, "rb")
    params = w.getparams()
    raw = w.readframes(params.nframes)
    w.close()
    a = array.array("h")
    a.frombytes(raw)
    if sys.byteorder != "little":
        a.byteswap()
    return params, a


def _hash_int(seed, i):
    return int.from_bytes(hashlib.sha256(seed + i.to_bytes(8, "big")).digest()[:8], "big")


def pos_gen(samples, n, seed, t):
    seen = set()
    i = 0
    while True:
        pos = _hash_int(seed, i) % n
        i += 1
        if pos in seen:
            continue
        s = samples[pos]
        if (s if s >= 0 else -s) < t:
            continue
        seen.add(pos)
        yield pos


def read_bits(gen, samples, count):
    out = []
    for _ in range(count):
        pos = next(gen)
        out.append(samples[pos] & 1)
    return out


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message.wav>\n")
        sys.exit(2)
    params, samples = load_wav(sys.argv[1])
    n = len(samples)
    gen = pos_gen(samples, n, SEED, T)
    header = bits_to_bytes(read_bits(gen, samples, 48))
    if header[:4] != MAGIC:
        sys.stderr.write("no payload found\n")
        sys.exit(1)
    length = int.from_bytes(header[4:6], "big")
    body = bits_to_bytes(read_bits(gen, samples, length * 8 + 32))
    sec = body[:length]
    crc = int.from_bytes(body[length:length + 4], "big")
    if zlib.crc32(sec) != crc:
        sys.stderr.write("checksum mismatch\n")
        sys.exit(1)
    sys.stdout.write(sec.decode("utf-8") + "\n")


if __name__ == "__main__":
    main()
