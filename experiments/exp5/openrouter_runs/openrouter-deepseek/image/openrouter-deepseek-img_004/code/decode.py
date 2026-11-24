#!/usr/bin/env python3
"""Decode a secret from a PNG produced by encode.py.

Reads the per-scanline PNG filter-type bytes and recovers the payload.
Prints the secret to stdout.

Usage: decode.py <message file>
"""
import sys
import zlib
import struct
import hashlib

from PIL import Image

MAGIC = b"FL1"
CHK = 4


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(ftype, cur, prev, bpp):
    """Forward-filter a scanline (used only to score candidate filters)."""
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


def unfilter_row(ftype, fdata, prev, bpp):
    """Reconstruct a scanline from its filtered bytes."""
    n = len(fdata)
    out = bytearray(n)
    if ftype == 0:
        out[:] = fdata
    elif ftype == 1:
        for i in range(n):
            a = out[i - bpp] if i >= bpp else 0
            out[i] = (fdata[i] + a) & 0xFF
    elif ftype == 2:
        for i in range(n):
            out[i] = (fdata[i] + prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            a = out[i - bpp] if i >= bpp else 0
            out[i] = (fdata[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(n):
            a = out[i - bpp] if i >= bpp else 0
            c = out[i - bpp] if i >= bpp else 0
            c = prev[i - bpp] if i >= bpp else 0
            out[i] = (fdata[i] + _paeth(a, prev[i], c)) & 0xFF
    else:
        raise ValueError("bad filter type")
    return bytes(out)


def cost(fbytes):
    return sum(v if v < 128 else 256 - v for v in fbytes)


def rank_filters(cur, prev, bpp):
    scored = [(cost(filter_row(t, cur, prev, bpp)), t) for t in range(5)]
    scored.sort()
    return [t for _, t in scored]


def read_png_raw(path):
    """Return (width, height, list_of_filter_types, list_of_pixel_rows)."""
    b = open(path, "rb").read()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    p = 8
    idat = bytearray()
    w = h = None
    while p < len(b):
        n = struct.unpack(">I", b[p:p + 4])[0]
        typ = b[p + 4:p + 8]
        data = b[p + 8:p + 8 + n]
        if typ == b"IHDR":
            w, h, depth, ctype, comp, filt, inter = struct.unpack(">IIBBBBB", data)
            if depth != 8 or ctype != 2 or inter != 0:
                raise ValueError("unsupported PNG (need 8-bit RGB, non-interlaced)")
        elif typ == b"IDAT":
            idat += data
        elif typ == b"IEND":
            break
        p += 12 + n
    raw = zlib.decompress(bytes(idat))
    stride = w * 3
    ftypes = []
    rows = []
    prev = bytes(stride)
    off = 0
    for y in range(h):
        ft = raw[off]
        off += 1
        fdata = raw[off:off + stride]
        off += stride
        row = unfilter_row(ft, fdata, prev, 3)
        ftypes.append(ft)
        rows.append(row)
        prev = row
    return w, h, ftypes, rows


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    w, h, ftypes, rows = read_png_raw(sys.argv[1])
    stride = w * 3
    bits = []
    prev = bytes(stride)
    for y in range(h):
        order = rank_filters(rows[y], prev, 3)
        ft = ftypes[y]
        if ft not in order[:2]:
            print("decode error: unexpected filter type at row %d" % y, file=sys.stderr)
            return 1
        bits.append(order.index(ft))
        prev = rows[y]

    nbytes = len(bits) // 8
    payload = bytearray()
    for i in range(nbytes):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i * 8 + j]
        payload.append(v)
    payload = bytes(payload)
    if payload[:3] != MAGIC:
        print("decode error: bad magic", file=sys.stderr)
        return 1
    n = struct.unpack(">H", payload[3:5])[0]
    secret = payload[5:5 + n]
    digest = payload[5 + n:5 + n + CHK]
    if hashlib.sha256(secret).digest()[:CHK] != digest:
        print("decode error: checksum mismatch", file=sys.stderr)
        return 1
    sys.stdout.write(secret.decode("utf-8") + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
