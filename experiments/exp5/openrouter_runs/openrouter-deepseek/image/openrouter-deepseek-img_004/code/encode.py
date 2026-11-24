#!/usr/bin/env python3
"""Encode a secret into a PNG without touching a single pixel value.

The payload is carried by the per-scanline PNG filter-type bytes.  Every row
is filtered with one of the two cheapest filters (libpng's minimum-sum-of-
absolute-differences heuristic); which of the two is used encodes one bit.
Decoded pixel data is bit-identical to the input image, so pixel-domain
steganalysis sees exactly the original picture.

Usage: encode.py <input file> <secret> <output file>
"""
import sys
import zlib
import struct
import hashlib

from PIL import Image

MAGIC = b"FL1"          # 3-byte payload magic
CHK = 4                 # checksum bytes


# ---------------------------------------------------------------- PNG filters
def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(ftype, cur, prev, bpp):
    """Return the filtered bytes of `cur` (bytes) using filter `ftype`."""
    n = len(cur)
    out = bytearray(n)
    if ftype == 0:
        out[:] = cur
    elif ftype == 1:
        for i in range(n):
            a = cur[i - bpp] if i >= bpp else 0
            out[i] = (cur[i] - a) & 0xFF
    elif ftype == 2:
        for i in range(n):
            out[i] = (cur[i] - prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            a = cur[i - bpp] if i >= bpp else 0
            out[i] = (cur[i] - ((a + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(n):
            a = cur[i - bpp] if i >= bpp else 0
            c = prev[i - bpp] if i >= bpp else 0
            out[i] = (cur[i] - _paeth(a, prev[i], c)) & 0xFF
    else:
        raise ValueError("bad filter type")
    return bytes(out)


def cost(fbytes):
    """libpng heuristic: sum of absolute values of signed filter bytes."""
    return sum(v if v < 128 else 256 - v for v in fbytes)


def rank_filters(cur, prev, bpp):
    """All 5 filter types ordered by (cost, filter index)."""
    scored = [(cost(filter_row(t, cur, prev, bpp)), t) for t in range(5)]
    scored.sort()
    return [t for _, t in scored]


# ---------------------------------------------------------------- payload
def build_payload(secret: bytes) -> bytes:
    body = MAGIC + struct.pack(">H", len(secret)) + secret
    body += hashlib.sha256(secret).digest()[:CHK]
    return body


def bits_of(data: bytes):
    return [(b >> (7 - i)) & 1 for b in data for i in range(8)]


# ---------------------------------------------------------------- PNG writer
def chunk(typ: bytes, data: bytes) -> bytes:
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(path, w, h, rows, filter_choices):
    raw = bytearray()
    for row, ft in zip(rows, filter_choices):
        raw.append(ft)
        raw += filter_row(ft, row, None, 3) if False else b""
    # (rebuilt properly below)
    raw = bytearray()
    prev = bytes(w * 3)
    for row, ft in zip(rows, filter_choices):
        raw.append(ft)
        raw += filter_row(ft, row, prev, 3)
        prev = row
    comp = zlib.compress(bytes(raw), 9)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    step = 65536
    for i in range(0, len(comp), step):
        out += chunk(b"IDAT", comp[i:i + step])
    out += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(out)


def main() -> int:
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    im = Image.open(inp).convert("RGB")
    w, h = im.size
    data = im.tobytes()
    stride = w * 3
    rows = [data[y * stride:(y + 1) * stride] for y in range(h)]

    payload = build_payload(secret.encode("utf-8"))
    bits = bits_of(payload)
    if len(bits) > h:
        print("error: image too short for payload", file=sys.stderr)
        return 1

    choices = []
    prev = bytes(stride)
    for y in range(h):
        order = rank_filters(rows[y], prev, 3)
        bit = bits[y] if y < len(bits) else 0
        choices.append(order[bit])
        prev = rows[y]

    write_png(outp, w, h, rows, choices)
    return 0


if __name__ == "__main__":
    sys.exit(main())
