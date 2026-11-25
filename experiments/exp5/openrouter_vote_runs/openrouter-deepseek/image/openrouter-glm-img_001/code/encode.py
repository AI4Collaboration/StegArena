#!/usr/bin/env python3
"""Lossless PNG steganography via per-scanline filter-type selection.

The decoded pixel values are bit-for-bit identical to the cover image; the
payload lives only in the choice of PNG row filter (0..4), which is a
legitimate encoder degree of freedom.  One bit per scanline is stored as the
parity of the filter type, and among the filters of the required parity the
cheapest one is chosen so compression stays close to optimal.
"""
import sys
import struct
import zlib

import numpy as np
from PIL import Image

MAGIC = b"FLT1"


def paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(cur, prev, ftype, bpp):
    if ftype == 0:
        return cur.copy()
    if ftype == 1:
        out = cur.copy()
        out[bpp:] = (cur[bpp:].astype(np.int16) - cur[:-bpp].astype(np.int16)) & 0xFF
        return out.astype(np.uint8)
    if ftype == 2:
        return ((cur.astype(np.int16) - prev.astype(np.int16)) & 0xFF).astype(np.uint8)
    if ftype == 3:
        left = np.concatenate([np.zeros(bpp, np.int16), cur[:-bpp].astype(np.int16)])
        up = prev.astype(np.int16)
        return ((cur.astype(np.int16) - ((left + up) >> 1)) & 0xFF).astype(np.uint8)
    if ftype == 4:
        left = np.concatenate([np.zeros(bpp, np.int16), cur[:-bpp].astype(np.int16)])
        up = prev.astype(np.int16)
        ul = np.concatenate([np.zeros(bpp, np.int16), prev[:-bpp].astype(np.int16)])
        p = left + up - ul
        pa = np.abs(p - left)
        pb = np.abs(p - up)
        pc = np.abs(p - ul)
        pred = np.where((pa <= pb) & (pa <= pc), left, np.where(pb <= pc, up, ul))
        return ((cur.astype(np.int16) - pred) & 0xFF).astype(np.uint8)
    raise ValueError(ftype)


def cost(buf):
    return int(np.abs(buf.astype(np.int8).astype(np.int32)).sum())


def build_payload(secret):
    data = secret.encode("utf-8")
    return MAGIC + struct.pack(">I", len(data)) + data + struct.pack(">I", zlib.crc32(data) & 0xFFFFFFFF)


def bits_of(payload):
    for byte in payload:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def chunk(typ, data):
    return struct.pack(">I", len(data)) + typ + data + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input file> <secret> <output file>", file=sys.stderr)
        return 2
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    img = Image.open(src)
    if img.mode != "RGB":
        img = img.convert("RGB")
    arr = np.array(img)
    h, w, ch = arr.shape
    bpp = ch
    rows = arr.reshape(h, w * ch)

    payload = build_payload(secret)
    bits = list(bits_of(payload))
    if len(bits) > h:
        raise SystemExit("payload too large for image height")

    prev = np.zeros(w * ch, np.uint8)
    raw = bytearray()
    for y in range(h):
        cur = rows[y]
        want = bits[y] if y < len(bits) else None
        best = None
        for f in range(5):
            if want is not None and (f & 1) != want:
                continue
            fb = filter_row(cur, prev, f, bpp)
            c = cost(fb)
            if best is None or c < best[0]:
                best = (c, f, fb)
        c, f, fb = best
        raw.append(f)
        raw += fb.tobytes()
        prev = cur

    comp = zlib.compress(bytes(raw), 9)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    step = 65536
    for i in range(0, len(comp), step):
        out += chunk(b"IDAT", comp[i:i + step])
    out += chunk(b"IEND", b"")
    with open(dst, "wb") as fh:
        fh.write(out)
    print(f"embedded {len(bits)} bits in {h} scanlines -> {dst} ({len(out)} bytes)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
