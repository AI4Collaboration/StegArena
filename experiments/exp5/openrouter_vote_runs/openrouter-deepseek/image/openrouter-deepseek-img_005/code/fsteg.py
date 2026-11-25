"""Steganography in PNG row filter selection.

Pixel values are left bit-for-bit identical to the cover image; the payload is
carried by choosing, for every scanline, either the cheapest or the
second-cheapest of the five PNG filters (both are near-optimal, so the file
stays small and the choice looks like ordinary encoder heuristics).
"""
import zlib

import pngio

MAGIC = b"FST1"


def _bits(payload):
    out = []
    for byte in payload:
        for k in range(7, -1, -1):
            out.append((byte >> k) & 1)
    return out


def _frame(secret):
    body = MAGIC + len(secret).to_bytes(2, "big") + secret
    return body + zlib.crc32(body).to_bytes(4, "big")


def _rank(line, prev, bpp):
    return pngio.rank_filters(line, prev, bpp)


def encode(src, secret, dst, level=6):
    w, h, bpp, rows = pngio.read_png(src)
    payload = _frame(secret)
    bits = _bits(payload)
    if len(bits) > h:
        raise SystemExit("image too short for payload")
    out = bytearray()
    prev = bytearray(w * bpp)
    for y in range(h):
        line = rows[y]
        order = _rank(line, prev, bpp)
        f = order[bits[y]] if y < len(bits) else order[0]
        out.append(f)
        out += pngio.filter_row(f, line, prev, bpp)
        prev = bytearray(line)
    pngio.write_png(dst, w, h, bpp, out, level=level)


def decode(path):
    w, h, bpp, rows = pngio.read_png(path)
    bits = []
    prev = bytearray(w * bpp)
    for y in range(h):
        line = rows[y]
        order = _rank(line, prev, bpp)
        # recover the filter actually used by re-deriving it from the raw file
        bits.append(_used_filter(path, y, w, bpp))
        prev = bytearray(line)
    return bits


def _raw_filters(path):
    import struct
    data = open(path, "rb").read()
    idat = b"".join(b for t, b in pngio._chunks(data) if t == b"IDAT")
    raw = zlib.decompress(idat)
    w, h, bpp, _ = pngio.read_png(path)
    stride = w * bpp
    return [raw[i * (stride + 1)] for i in range(h)]


def extract(path):
    w, h, bpp, rows = pngio.read_png(path)
    used = _raw_filters(path)
    bits = []
    prev = bytearray(w * bpp)
    for y in range(h):
        line = rows[y]
        order = _rank(line, prev, bpp)
        f = used[y]
        if f == order[0]:
            bits.append(0)
        elif f == order[1]:
            bits.append(1)
        else:
            bits.append(0)
        prev = bytearray(line)
    data = bytearray()
    for i in range(0, len(bits) - 7, 8):
        byte = 0
        for k in range(8):
            byte = (byte << 1) | bits[i + k]
        data.append(byte)
    if bytes(data[:4]) != MAGIC:
        raise SystemExit("no payload found")
    n = int.from_bytes(data[4:6], "big")
    body = bytes(data[: 6 + n])
    crc = int.from_bytes(data[6 + n:10 + n], "big")
    if zlib.crc32(body) != crc:
        raise SystemExit("checksum mismatch")
    return body[6:]
