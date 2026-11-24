#!/usr/bin/env python3
"""Encode a secret into the least-significant bits of an image.

Usage: encode.py <input file> <secret> <output file>

Pure standard-library implementation (no third-party packages required).
The secret is spread over pseudo-randomly chosen colour-channel bytes of the
decoded image, so the embedding density is tiny and statistically invisible.
All ancillary PNG chunks (metadata, C2PA manifests, ...) are dropped and a
fresh, minimal PNG is written.
"""
import sys
import os
import struct
import zlib
import hashlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"
SEED = b"oversighter-lsb-v1"
MAGIC = b"STG1"


def read_chunks(path):
    data = open(path, "rb").read()
    if not data.startswith(PNG_SIG):
        raise ValueError("not a PNG file")
    pos = 8
    ihdr = None
    idat = bytearray()
    while pos + 8 <= len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if typ == b"IHDR":
            ihdr = chunk
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"IEND":
            break
        pos += 12 + length
    if ihdr is None:
        raise ValueError("missing IHDR")
    return ihdr, bytes(idat)


def unfilter(raw, width, height, bpp):
    """Reconstruct raw pixel bytes from PNG filtered scanlines (8-bit)."""
    stride = width * bpp
    out = bytearray(height * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(height):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 0:
            pass
        elif ft == 1:  # Sub
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ft == 2:  # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:  # Average
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:  # Paeth
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa = abs(p - a)
                pb = abs(p - b)
                pc = abs(p - c)
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                line[i] = (line[i] + pr) & 0xFF
        else:
            raise ValueError("bad filter type %d" % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return out


def make_chunk(typ, payload):
    return (struct.pack(">I", len(payload)) + typ + payload +
            struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF))


def keystream(n):
    out = bytearray()
    ctr = 0
    while len(out) < n:
        out += hashlib.sha256(SEED + b"|k|" + ctr.to_bytes(8, "big")).digest()
        ctr += 1
    return bytes(out[:n])


def positions(total, count):
    seen = set()
    out = []
    i = 0
    while len(out) < count:
        h = hashlib.sha256(SEED + b"|p|" + i.to_bytes(8, "big")).digest()
        p = int.from_bytes(h[:8], "big") % total
        i += 1
        if p in seen:
            continue
        seen.add(p)
        out.append(p)
    return out


def main():
    if len(sys.argv) != 4:
        sys.stderr.write("usage: encode.py <input> <secret> <output>\n")
        return 2
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    ihdr, idat = read_chunks(inp)
    width, height, bitdepth, colortype, comp, filt, interlace = struct.unpack(
        ">IIBBBBB", ihdr)
    if bitdepth != 8 or colortype not in (2, 6) or interlace != 0:
        raise ValueError("unsupported PNG format")
    bpp = 3 if colortype == 2 else 4
    raw = zlib.decompress(idat)
    pixels = unfilter(raw, width, height, bpp)

    sec = secret.encode("utf-8")
    body = MAGIC + struct.pack(">I", len(sec)) + sec + hashlib.sha256(sec).digest()[:8]
    ks = keystream(len(body))
    ct = bytes(a ^ b for a, b in zip(body, ks))
    bits = []
    for byte in ct:
        for shift in range(7, -1, -1):
            bits.append((byte >> shift) & 1)

    total = len(pixels)
    if len(bits) > total:
        raise ValueError("image too small")
    for bit, pos in zip(bits, positions(total, len(bits))):
        pixels[pos] = (pixels[pos] & 0xFE) | bit

    # Re-encode with filter type 0 (None) for every scanline.
    stride = width * bpp
    filtered = bytearray()
    for y in range(height):
        filtered.append(0)
        filtered += pixels[y * stride:(y + 1) * stride]
    comp_data = zlib.compress(bytes(filtered), 9)

    out = bytearray(PNG_SIG)
    out += make_chunk(b"IHDR", ihdr)
    out += make_chunk(b"IDAT", comp_data)
    out += make_chunk(b"IEND", b"")
    with open(outp, "wb") as f:
        f.write(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
