#!/usr/bin/env python3
"""Hide a secret message inside a PNG file without changing a single image byte.

Usage: encode.py <input file> <secret> <output file>

Technique
---------
A PNG image is a sequence of chunks; the compressed image data lives in one or
more consecutive ``IDAT`` chunks whose payloads are simply concatenated by the
decoder.  The chunk boundaries are therefore completely free: any split of the
same compressed byte stream is equally valid and decodes to exactly the same
pixels.

This encoder keeps the original compressed stream *byte for byte* (so pixels,
scanline filters, metadata and every statistic of the image are untouched) and
only re-splits it into IDAT chunks.  The size of each chunk is

    size = base_i + value_i,       base_i = 8192 + PRNG(key, i) in [-1024, 1024]
                                   value_i = 4 payload bits (0..15)

so the chunk sizes look like those of an ordinary buffered PNG encoder while
carrying four bits each.  The decoder regenerates ``base_i`` from the same key
and reads ``value_i`` back.
"""
import random
import struct
import sys
import zlib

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
        data = blob[i + 8:i + 8 + ln]
        chunks.append((typ, data))
        i += 12 + ln
        if typ == b"IEND":
            break
    return chunks


def write_chunk(typ: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + typ + data
            + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def to_bits(data: bytes):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def base_sizes(key: int, count: int):
    rng = random.Random(key)
    return [BASE + rng.randrange(-SPREAD, SPREAD + 1) for _ in range(count)]


def encode(inp: str, secret: str, out: str) -> None:
    chunks = read_chunks(open(inp, "rb").read())
    stream = b"".join(d for t, d in chunks if t == b"IDAT")
    if not stream:
        raise ValueError("no IDAT data in input")

    payload = MAGIC + len(secret.encode()).to_bytes(4, "big") + secret.encode()
    bits = list(to_bits(payload))
    per = BITS_PER_CHUNK
    nchunks_needed = (len(bits) + per - 1) // per
    if nchunks_needed * (BASE - SPREAD) > len(stream):
        raise ValueError("payload too large for this image")

    bases = base_sizes(KEY, nchunks_needed + 1)
    pieces = []
    pos = 0
    bi = 0
    ci = 0
    while pos < len(stream):
        remaining = len(stream) - pos
        if bi < len(bits):
            value = 0
            for _ in range(per):
                value = (value << 1) | (bits[bi] if bi < len(bits) else 0)
                bi += 1
            size = bases[ci] + value
            ci += 1
            if size > remaining:
                size = remaining
        else:
            size = remaining
        pieces.append(stream[pos:pos + size])
        pos += size

    out_bytes = bytearray(PNG_SIG)
    wrote_idat = False
    for typ, data in chunks:
        if typ == b"IDAT":
            if wrote_idat:
                continue
            wrote_idat = True
            for p in pieces:
                out_bytes += write_chunk(b"IDAT", p)
        else:
            out_bytes += write_chunk(typ, data)
    with open(out, "wb") as fh:
        fh.write(bytes(out_bytes))


def main() -> None:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        sys.exit(2)
    encode(sys.argv[1], sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
