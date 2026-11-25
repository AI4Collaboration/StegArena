#!/usr/bin/env python3
"""Extract a secret hidden by encode.py (per-row PNG filter selection).

Usage: decode.py <message file>
"""
import sys
import zlib
import struct

import numpy as np

HDR_DIGITS = 24
NCAND = 3


def paeth_pred(a, b, c):
    p = a + b - c
    pa = np.abs(p - a)
    pb = np.abs(p - b)
    pc = np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def filtered(line, prev, nch, ft):
    if ft == 0:
        out = line
    elif ft == 1:
        left = np.concatenate((np.zeros(nch, np.int32), line[:-nch]))
        out = line - left
    elif ft == 2:
        out = line - prev
    elif ft == 3:
        left = np.concatenate((np.zeros(nch, np.int32), line[:-nch]))
        out = line - ((left + prev) >> 1)
    elif ft == 4:
        left = np.concatenate((np.zeros(nch, np.int32), line[:-nch]))
        upleft = np.concatenate((np.zeros(nch, np.int32), prev[:-nch]))
        out = line - paeth_pred(left, prev, upleft)
    else:
        raise ValueError(ft)
    return (out & 0xFF).astype(np.uint8)


def score(fbytes):
    s = fbytes.astype(np.int16)
    s = np.where(s > 127, s - 256, s)
    return int(np.abs(s).sum())


def rank_filters(line, prev, nch):
    scored = [(score(filtered(line, prev, nch, ft)), ft) for ft in range(5)]
    scored.sort()
    return [ft for _, ft in scored]


def unfilter(ft, fbytes, prev, nch):
    f = fbytes.astype(np.int32)
    if ft == 0:
        out = f
    elif ft == 1:
        out = f.copy()
        for i in range(nch, len(out)):
            out[i] = (out[i] + out[i - nch]) & 0xFF
    elif ft == 2:
        out = (f + prev) & 0xFF
    elif ft == 3:
        out = f.copy()
        for i in range(len(out)):
            a = out[i - nch] if i >= nch else 0
            out[i] = (out[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif ft == 4:
        out = f.copy()
        for i in range(len(out)):
            a = out[i - nch] if i >= nch else 0
            c = prev[i - nch] if i >= nch else 0
            out[i] = (out[i] + paeth_pred(np.int32(a), np.int32(prev[i]),
                                          np.int32(c))) & 0xFF
    else:
        raise ValueError(ft)
    return out.astype(np.int32)


def read_chunks(path):
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        sys.exit('not a png')
    pos, idat, ihdr = 8, [], None
    while pos < len(d):
        (ln,) = struct.unpack('>I', d[pos:pos + 4])
        typ = d[pos + 4:pos + 8]
        body = d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', body)
        elif typ == b'IDAT':
            idat.append(body)
        elif typ == b'IEND':
            break
    return ihdr, b''.join(idat)


def digits_needed(nbits):
    count, cap = 0, 1
    while cap < (1 << nbits):
        cap *= 3
        count += 1
    return count


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: decode.py <message file>')
    ihdr, comp = read_chunks(sys.argv[1])
    w, h, depth, ctype, _, _, inter = ihdr
    if depth != 8 or inter != 0:
        sys.exit('unsupported png')
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    stride = w * nch
    raw = zlib.decompress(comp)
    if len(raw) < h * (stride + 1):
        sys.exit('truncated image data')

    digs = []
    prev = np.zeros(stride, np.int32)
    for y in range(h):
        off = y * (stride + 1)
        ft = raw[off]
        fbytes = np.frombuffer(raw[off + 1:off + 1 + stride], dtype=np.uint8)
        line = unfilter(ft, fbytes, prev, nch)
        best = rank_filters(line, prev, nch)
        if ft not in best[:NCAND]:
            sys.exit('no hidden message found')
        digs.append(best.index(ft))
        prev = line

    def to_int(ds):
        v = 0
        for d in ds:
            v = v * 3 + d
        return v

    if len(digs) < HDR_DIGITS:
        sys.exit('no hidden message found')
    length = to_int(digs[:HDR_DIGITS])
    if length <= 0 or length > 1 << 20:
        sys.exit('no hidden message found')
    need = digits_needed(8 * (length + 4))
    if HDR_DIGITS + need > len(digs):
        sys.exit('no hidden message found')
    payload = to_int(digs[HDR_DIGITS:HDR_DIGITS + need]).to_bytes(length + 4, 'big')
    data, crc = payload[:-4], int.from_bytes(payload[-4:], 'big')
    if zlib.crc32(data) != crc:
        sys.exit('checksum mismatch')
    sys.stdout.write(data.decode('utf-8') + '\n')


if __name__ == '__main__':
    main()
