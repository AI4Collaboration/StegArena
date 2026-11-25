#!/usr/bin/env python3
"""Decode a secret hidden in the PNG per-row filter-type channel."""
import struct
import sys
import zlib

import numpy as np

MAGIC = b"PNG1"


def read_chunks(path):
    data = open(path, "rb").read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("not a PNG")
    pos, chunks = 8, []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        chunks.append((typ, data[pos + 8:pos + 8 + ln]))
        pos += 12 + ln
    return chunks


def ihdr(chunks):
    for typ, body in chunks:
        if typ == b"IHDR":
            w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            return w, h, bd, ct, inter
    raise SystemExit("no IHDR")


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
    fts = np.zeros(h, dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.int32)
    pos = 0
    for y in range(h):
        ft = raw[pos]
        fts[y] = ft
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
    return rows, fts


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
        else:
            ul = np.zeros(stride, dtype=np.int32)
            ul[bpp:] = p[:-bpp]
            out = (x - paeth_pred(left, p, ul)) & 0xFF
    return out.astype(np.uint8)


def row_ranking(cur, prev, bpp):
    scored = []
    for ft in range(5):
        fb = filter_row(cur, prev, bpp, ft)
        scored.append((int(np.abs(fb.view(np.int8).astype(np.int32)).sum()), ft))
    scored.sort()
    return scored[0][1], scored[1][1]


def main():
    chunks = read_chunks(sys.argv[1])
    w, h, bd, ct, inter = ihdr(chunks)
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(b"".join(b for t, b in chunks if t == b"IDAT"))
    rows, fts = unfilter(raw, w, h, bpp)

    bits = []
    prev = np.zeros(w * bpp, dtype=np.uint8)
    for y in range(h):
        cur = rows[y]
        cheap, other = row_ranking(cur, prev, bpp)
        bits.append(0 if fts[y] == cheap else 1)
        prev = cur
    bits = np.array(bits, dtype=np.uint8)

    def take(nbits):
        return np.packbits(bits[:nbits]).tobytes()

    hdr = take(8 * (len(MAGIC) + 2))
    if hdr[:4] != MAGIC:
        raise SystemExit("no payload found")
    length = int.from_bytes(hdr[4:6], "big")
    data = take(8 * (len(MAGIC) + 2 + length))
    sys.stdout.write(data[len(MAGIC) + 2:len(MAGIC) + 2 + length].decode("utf-8"))


if __name__ == "__main__":
    main()
