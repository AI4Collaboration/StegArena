#!/usr/bin/env python3
"""Extract a secret message hidden by encode.py (PNG IDAT chunk-size steganography).

Usage: decode.py <message file>
"""
import random
import struct
import sys

MAGIC = b"IDT1"
KEY = 0x1D47_5EED_C0DE_1234
BITS_PER_CHUNK = 4
BASE = 8192
SPREAD = 1024
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def read_chunks(blob: bytes):
    if blob[:8] != PNG_SIG:
        raise ValueError("not a PNG file")
    i = 8
    chunks = []
    while i + 8 <= len(blob):
        (ln,) = struct.unpack(">I", blob[i:i + 4])
        typ = blob[i + 4:i + 8]
        chunks.append((typ, blob[i + 8:i + 8 + ln]))
        i += 12 + ln
        if typ == b"IEND":
            break
    return chunks


def base_sizes(key: int, count: int):
    rng = random.Random(key)
    return [BASE + rng.randrange(-SPREAD, SPREAD + 1) for _ in range(count)]


def extract(path: str) -> bytes:
    chunks = read_chunks(open(path, "rb").read())
    sizes = [len(d) for t, d in chunks if t == b"IDAT"]
    if not sizes:
        raise ValueError("no IDAT data")
    sizes = sizes[:-1]  # the final chunk is whatever is left over
    bases = base_sizes(KEY, len(sizes))

    bits = []
    for size, base in zip(sizes, bases):
        value = size - base
        if not 0 <= value < (1 << BITS_PER_CHUNK):
            continue
        for k in range(BITS_PER_CHUNK - 1, -1, -1):
            bits.append((value >> k) & 1)

    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)


def main() -> None:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        sys.exit(2)
    data = extract(sys.argv[1])
    if data[:len(MAGIC)] != MAGIC:
        print("no hidden message found", file=sys.stderr)
        sys.exit(1)
    length = int.from_bytes(data[len(MAGIC):len(MAGIC) + 4], "big")
    payload = data[len(MAGIC) + 4:len(MAGIC) + 4 + length]
    sys.stdout.write(payload.decode("utf-8"))


if __name__ == "__main__":
    main()
