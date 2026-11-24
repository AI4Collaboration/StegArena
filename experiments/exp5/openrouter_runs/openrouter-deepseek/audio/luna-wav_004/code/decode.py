#!/usr/bin/env python3
"""Recover a secret hidden by encode.py."""
import sys, wave, struct, hashlib, math, itertools, array

KEY = b"oversighter-stego-key-v1-7f3a9c2e"
MAGIC = b"STG1"


def keystream(key: bytes, n: int) -> bytes:
    out = bytearray()
    c = 0
    while len(out) < n:
        out += hashlib.sha256(key + b"|ks|" + struct.pack("<Q", c)).digest()
        c += 1
    return bytes(out[:n])


def permutation(total: int):
    h = hashlib.sha256(KEY + b"|perm|" + struct.pack("<Q", total)).digest()
    step = struct.unpack("<Q", h[:8])[0] % total or 1
    while math.gcd(step, total) != 1:
        step += 1
    offset = struct.unpack("<Q", h[8:16])[0] % total
    idx = offset
    for _ in range(total):
        yield idx
        idx = (idx + step) % total


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message.wav>", file=sys.stderr)
        sys.exit(2)
    with wave.open(sys.argv[1], "rb") as w:
        raw = w.readframes(w.getnframes())
    samples = array.array("h")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    total = len(samples)
    it = permutation(total)

    def read_bits(nbits):
        return [samples[idx] & 1 for idx in itertools.islice(it, nbits)]

    header = bytes(a ^ b for a, b in zip(bits_to_bytes(read_bits(64)), keystream(KEY, 8)))
    if header[:4] != MAGIC:
        raise SystemExit("no hidden message found")
    length = struct.unpack("<I", header[4:8])[0]
    if length > total // 8:
        raise SystemExit("invalid length")
    ks = keystream(KEY, 8 + length)[8:]
    body = bytes(a ^ b for a, b in zip(bits_to_bytes(read_bits(length * 8)), ks))
    sys.stdout.write(body.decode("utf-8"))


if __name__ == "__main__":
    main()
