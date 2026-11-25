#!/usr/bin/env python3
"""Encode a secret into a PNG using the per-row filter-type channel.

The pixel data is left bit-exact; only the choice of PNG scanline filter is
used to carry the payload (bit 0 -> cheapest filter for that row, bit 1 ->
second cheapest).  Nothing in the pixel planes, metadata or chunk layout
changes, so LSB / chi-square / appended-data / ancillary-chunk analysis finds
nothing.
"""
import struct
import sys
import zlib

import numpy as np

MAGIC = b"PNG1"


# ---------------------------------------------------------------- PNG I/O
def read_chunks(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a PNG")
    pos, chunks = 8, []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + ln]
        chunks.append((typ, body))
        pos += 12 + ln
    return chunks


def ihdr(chunks):
    for typ, body in chunks:
        if typ == b"IHDR":
            w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            return w, h, bd, ct, inter
    raise SystemExit("no IHDR")


def idat_bytes(chunks):
    return b"".join(b for t, b in chunks if t == b"IDAT")


def rebuild(chunks, raw, level=9):
    comp = zlib.compress(raw, level)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    placed = False
    for typ, body in chunks:
        if typ == b"IDAT":
            if placed:
                continue
            placed = True
            body = comp
        out += struct.pack(">I", len(body)) + typ + body
        out += struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF)
    return bytes(out)


# ------------------------------------------------------------- filtering
def paeth_pred(a, b, c):
    p = a + b - c
    pa, pb, pc = np.abs(p - a), np.abs(p - b), np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def paeth_scalar(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def unfilter(raw, w, h, bpp):
    stride = w * bpp
    rows = np.zeros((h, stride), dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.int32)
    pos = 0
    for y in range(h):
        ft = raw[pos]
        pos += 1
        line = np.frombuffer(raw[pos:pos + stride], dtype=np.uint8).astype(np.int32).copy()
        pos += stride
        if ft == 0:
            cur = line
        elif ft == 1:
            cur = line
            for c in range(bpp):
                cur[c::bpp] = np.cumsum(cur[c::bpp]) & 0xFF
        elif ft == 2:
            cur = (line + prev) & 0xFF
        elif ft == 3:
            cur = line
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + int(prev[i])) >> 1)) & 0xFF
        elif ft == 4:
            cur = line
            for i in range(stride):
                a = int(cur[i - bpp]) if i >= bpp else 0
                b = int(prev[i])
                c = int(prev[i - bpp]) if i >= bpp else 0
                cur[i] = (cur[i] + paeth_scalar(a, b, c)) & 0xFF
        else:
            raise SystemExit("bad filter %d" % ft)
        rows[y] = cur.astype(np.uint8)
        prev = rows[y].astype(np.int32)
    return rows


def filter_row(cur, prev, bpp, ft):
    x = cur.astype(np.int32)
    p = prev.astype(np.int32)
    stride = x.size
    if ft == 0:
        out = x
    elif ft == 1:
        out = x.copy()
        out[bpp:] = (x[bpp:] - x[:-bpp]) & 0xFF
    elif ft == 2:
        out = (x - p) & 0xFF
    else:
        left = np.zeros(stride, dtype=np.int32)
        left[bpp:] = x[:-bpp]
        if ft == 3:
            out = (x - ((left + p) >> 1)) & 0xFF
        elif ft == 4:
            ul = np.zeros(stride, dtype=np.int32)
            ul[bpp:] = p[:-bpp]
            out = (x - paeth_pred(left, p, ul)) & 0xFF
        else:
            raise SystemExit("bad filter")
    return out.astype(np.uint8)


def row_ranking(cur, prev, bpp):
    """Return (cheapest, second_cheapest) filter ids, deterministic on ties."""
    scored = []
    for ft in range(5):
        fb = filter_row(cur, prev, bpp, ft)
        cost = int(np.abs(fb.view(np.int8).astype(np.int32)).sum())
        scored.append((cost, ft))
    scored.sort()
    return scored[0][1], scored[1][1]


# ------------------------------------------------------------------ main
def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    chunks = read_chunks(inp)
    w, h, bd, ct, inter = ihdr(chunks)
    if bd != 8 or inter != 0 or ct not in (0, 2, 4, 6):
        raise SystemExit("unsupported PNG (need 8-bit non-interlaced)")
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat_bytes(chunks))
    rows = unfilter(raw, w, h, bpp)

    payload = MAGIC + len(secret).to_bytes(2, "big") + secret.encode("utf-8")
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    if bits.size > h:
        raise SystemExit("payload too large for this carrier")

    out = bytearray()
    prev = np.zeros(w * bpp, dtype=np.uint8)
    for y in range(h):
        cur = rows[y]
        cheap, other = row_ranking(cur, prev, bpp)
        ft = cheap if (y >= bits.size or bits[y] == 0) else other
        out.append(ft)
        out += filter_row(cur, prev, bpp, ft).tobytes()
        prev = cur

    open(outp, "wb").write(rebuild(chunks, bytes(out)))


if __name__ == "__main__":
    main()
