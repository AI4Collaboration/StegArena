#!/usr/bin/env python3
"""Decode a secret hidden in the PNG per-scanline filter-type channel."""
import sys
import zlib
import struct

import numpy as np

MAGIC = b"STG1"
CHANNELS = {0: 1, 2: 3, 4: 2, 6: 4}


def paeth(a, b, c):
    p = a.astype(np.int32) + b.astype(np.int32) - c.astype(np.int32)
    pa = np.abs(p - a)
    pb = np.abs(p - b)
    pc = np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c)).astype(np.uint8)


def filter_row(raw, prior, ftype, bpp):
    raw = raw.astype(np.int32)
    prior = prior.astype(np.int32)
    left = np.zeros_like(raw)
    left[bpp:] = raw[:-bpp]
    if ftype == 0:
        out = raw
    elif ftype == 1:
        out = raw - left
    elif ftype == 2:
        out = raw - prior
    elif ftype == 3:
        out = raw - (left + prior) // 2
    elif ftype == 4:
        upleft = np.zeros_like(raw)
        upleft[bpp:] = prior[:-bpp]
        out = raw - paeth(left, prior, upleft).astype(np.int32)
    else:
        raise ValueError("bad filter")
    return (out & 0xFF).astype(np.uint8)


def filter_cost(raw, prior, ftype, bpp):
    f = filter_row(raw, prior, ftype, bpp).astype(np.int8).astype(np.int32)
    return int(np.abs(f).sum())


def unfilter_row(prior, ftype, data, bpp):
    data = data.astype(np.int32)
    prior = prior.astype(np.int32)
    left = np.zeros_like(data)
    if ftype == 0:
        out = data
    elif ftype == 1:
        out = data.copy()
        for i in range(bpp, len(out)):
            out[i] = (out[i] + out[i - bpp]) & 0xFF
    elif ftype == 2:
        out = data + prior
    elif ftype == 3:
        out = data.copy()
        for i in range(len(out)):
            l = out[i - bpp] if i >= bpp else 0
            out[i] = (out[i] + ((l + prior[i]) >> 1)) & 0xFF
    elif ftype == 4:
        out = data.copy()
        for i in range(len(out)):
            a = out[i - bpp] if i >= bpp else 0
            b = prior[i]
            c = prior[i - bpp] if i >= bpp else 0
            out[i] = (out[i] + paeth(np.array([a], np.uint8), np.array([b], np.uint8),
                                     np.array([c], np.uint8))[0]) & 0xFF
    else:
        raise ValueError("bad filter")
    return (out & 0xFF).astype(np.uint8)


def read_chunks(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos = 8
    chunks = []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        ctype = data[pos + 4:pos + 8]
        payload = data[pos + 8:pos + 8 + length]
        chunks.append((ctype, payload))
        pos += 12 + length
        if ctype == b"IEND":
            break
    return chunks


def main():
    if len(sys.argv) != 2:
        print("usage: decode.py <message file>", file=sys.stderr)
        return 2
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    ihdr = None
    idat = bytearray()
    for ctype, payload in read_chunks(data):
        if ctype == b"IHDR":
            ihdr = payload
        elif ctype == b"IDAT":
            idat += payload
    w, h, depth, ctype_, comp, filt, interlace = struct.unpack(">IIBBBBB", ihdr)
    if depth != 8 or interlace != 0:
        raise SystemExit("unsupported PNG variant")
    ch = CHANNELS[ctype_]
    raw = zlib.decompress(bytes(idat))
    stride = 1 + w * ch
    if len(raw) < stride * h:
        raise SystemExit("truncated image data")

    prior = np.zeros(w * ch, dtype=np.uint8)
    bits = []
    for y in range(h):
        off = y * stride
        ftype = raw[off]
        line = np.frombuffer(raw[off + 1:off + stride], dtype=np.uint8)
        row = unfilter_row(prior, ftype, line, ch)
        costs = [filter_cost(row, prior, t, ch) for t in range(5)]
        order = sorted(range(5), key=lambda t: (costs[t], t))
        rank = order.index(ftype) if ftype in order[:4] else 0
        bits.append((rank >> 1) & 1)
        bits.append(rank & 1)
        prior = row

    payload = np.packbits(np.array(bits, dtype=np.uint8)).tobytes()
    if not payload.startswith(MAGIC):
        raise SystemExit("no hidden message found")
    (length,) = struct.unpack(">I", payload[4:8])
    secret = payload[8:8 + length].decode()
    sys.stdout.write(secret + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
