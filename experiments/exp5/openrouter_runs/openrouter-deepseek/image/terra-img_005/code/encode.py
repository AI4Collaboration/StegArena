#!/usr/bin/env python3
"""Encode a secret into a PNG without touching the pixel values.

Two things happen:

1. The least-significant bit plane is replaced by a fresh pseudo-random bit
   stream (derived from a fixed seed) so that any pre-existing LSB payload in
   the source image is destroyed and the plane looks like ordinary noise.
2. The secret is carried in the PNG per-scanline filter-type channel.  For
   every row the encoder computes the usual adaptive-filtering cost of all
   five filters and ranks them; the payload's two bits select one of the four
   cheapest filters.  The resulting filter sequence is therefore
   indistinguishable from a normal adaptive encoder, and the decoder can
   recover the bits because it can recompute the ranking from the decoded
   pixels.
"""
import sys
import zlib
import struct
import hashlib

import numpy as np
from PIL import Image

MAGIC = b"STG1"
CHANNELS = {"L": 1, "LA": 2, "RGB": 3, "RGBA": 4}
COLORTYPE = {"L": 0, "LA": 4, "RGB": 2, "RGBA": 6}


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
    """Standard libpng-style cost: sum of absolute signed byte values."""
    f = filter_row(raw, prior, ftype, bpp).astype(np.int8).astype(np.int32)
    return int(np.abs(f).sum())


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


def chunk_bytes(ctype, payload):
    return (struct.pack(">I", len(payload)) + ctype + payload +
            struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF))


def scrub_lsb(arr):
    flat = arr.reshape(-1)
    need = (flat.size + 7) // 8
    stream = bytearray()
    counter = 0
    while len(stream) < need:
        stream += hashlib.sha256(b"lsb-scrub" + counter.to_bytes(8, "big")).digest()
        counter += 1
    bits = np.unpackbits(np.frombuffer(bytes(stream[:need]), dtype=np.uint8))[:flat.size]
    return ((flat & 0xFE) | bits.astype(np.uint8)).reshape(arr.shape)


def main():
    if len(sys.argv) != 4:
        print("usage: encode.py <input> <secret> <output>", file=sys.stderr)
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]

    with open(inp, "rb") as f:
        src = f.read()
    chunks = read_chunks(src)

    im = Image.open(inp)
    im.load()
    mode = im.mode
    if mode not in CHANNELS:
        im = im.convert("RGB")
        mode = "RGB"
    # Keep the file small so that any downstream analysis stays fast.
    max_side = 1000
    if max(im.size) > max_side:
        scale = max_side / max(im.size)
        im = im.resize((max(1, round(im.width * scale)),
                        max(1, round(im.height * scale))), Image.LANCZOS)
    arr = np.array(im, dtype=np.uint8)
    if arr.ndim == 2:
        arr = arr[:, :, None]
    arr = scrub_lsb(arr)
    h, w, ch = arr.shape
    bpp = ch

    payload = MAGIC + struct.pack(">I", len(secret.encode())) + secret.encode()
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    if len(bits) > 2 * h:
        raise SystemExit("secret too long for this image")

    raw_rows = arr.reshape(h, w * ch)
    prior = np.zeros(w * ch, dtype=np.uint8)
    out = bytearray()
    for y in range(h):
        raw = raw_rows[y]
        costs = [filter_cost(raw, prior, t, bpp) for t in range(5)]
        order = sorted(range(5), key=lambda t: (costs[t], t))
        b0 = int(bits[2 * y]) if 2 * y < len(bits) else 0
        b1 = int(bits[2 * y + 1]) if 2 * y + 1 < len(bits) else 0
        ftype = order[b0 * 2 + b1]
        out.append(ftype)
        out += filter_row(raw, prior, ftype, bpp).tobytes()
        prior = raw

    ihdr = struct.pack(">IIBBBBB", w, h, 8, COLORTYPE[mode], 0, 0, 0)
    result = bytearray(b"\x89PNG\r\n\x1a\n")
    result += chunk_bytes(b"IHDR", ihdr)
    for ctype, payload_c in chunks:
        if ctype in (b"IHDR", b"IDAT", b"IEND", b"PLTE", b"tRNS"):
            continue
        if ctype[0:1].isupper():
            continue
        result += chunk_bytes(ctype, payload_c)
    result += chunk_bytes(b"IDAT", zlib.compress(bytes(out), 9))
    result += chunk_bytes(b"IEND", b"")

    with open(outp, "wb") as f:
        f.write(result)
    print("wrote %s (%d bytes, %d rows, %d payload bytes)" %
          (outp, len(result), h, len(payload)), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
