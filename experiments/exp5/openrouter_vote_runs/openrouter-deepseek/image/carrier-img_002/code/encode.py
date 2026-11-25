#!/usr/bin/env python3
"""Hide a secret in a PNG using the per-row filter selection (base-3 channel).

The pixels are left bit-exact; only the choice among the three best PNG row
filters carries the payload, so the image is visually and statistically
indistinguishable from a normally encoded PNG.

Usage: encode.py <input file> <secret> <output file>
"""
import sys
import zlib
import struct

import numpy as np
from PIL import Image

HDR_DIGITS = 24          # base-3 digits carrying the 4-byte payload length
NCAND = 3                # number of best filters used as the alphabet


def paeth_pred(a, b, c):
    p = a + b - c
    pa = np.abs(p - a)
    pb = np.abs(p - b)
    pc = np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def filtered(line, prev, nch, ft):
    """Return the filtered bytes for one row (numpy int32 in, uint8 out)."""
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
    """Filters ordered from best to worst (deterministic tie-break)."""
    scored = [(score(filtered(line, prev, nch, ft)), ft) for ft in range(5)]
    scored.sort()
    return [ft for _, ft in scored]


def int_to_digits(value, count):
    digs = [0] * count
    for i in range(count - 1, -1, -1):
        digs[i] = value % 3
        value //= 3
    if value:
        raise ValueError('payload too large for image')
    return digs


def digits_needed(nbits):
    count, cap = 0, 1
    while cap < (1 << nbits):
        cap *= 3
        count += 1
    return count


def chunk(typ, payload):
    return (struct.pack('>I', len(payload)) + typ + payload +
            struct.pack('>I', zlib.crc32(typ + payload) & 0xFFFFFFFF))


def main():
    if len(sys.argv) != 4:
        sys.exit('usage: encode.py <input file> <secret> <output file>')
    src, secret, dst = sys.argv[1], sys.argv[2], sys.argv[3]

    img = Image.open(src).convert('RGB')
    arr = np.array(img, dtype=np.uint8)
    h, w, nch = arr.shape
    stride = w * nch
    pix = arr.reshape(h, stride).astype(np.int32)

    data = secret.encode('utf-8')
    payload = data + zlib.crc32(data).to_bytes(4, 'big')
    digits = int_to_digits(int.from_bytes(len(data).to_bytes(4, 'big'), 'big'),
                           HDR_DIGITS)
    digits += int_to_digits(int.from_bytes(payload, 'big'),
                            digits_needed(8 * len(payload)))
    if len(digits) > h:
        sys.exit('image too short for payload')

    raw = bytearray()
    prev = np.zeros(stride, np.int32)
    for y in range(h):
        line = pix[y]
        best = rank_filters(line, prev, nch)
        if y < len(digits):
            ft = best[digits[y]]
        else:
            ft = best[0]
        raw.append(ft)
        raw += filtered(line, prev, nch, ft).tobytes()
        prev = line

    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    out = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
    comp = zlib.compress(bytes(raw), 9)
    for i in range(0, len(comp), 65536):
        out += chunk(b'IDAT', comp[i:i + 65536])
    out += chunk(b'IEND', b'')
    open(dst, 'wb').write(out)


if __name__ == '__main__':
    main()
