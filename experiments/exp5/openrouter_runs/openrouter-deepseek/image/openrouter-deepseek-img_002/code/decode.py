#!/usr/bin/env python3
"""Decode a secret embedded by encode.py.

Usage: decode.py <message file>
Prints the secret to standard output.
"""
import sys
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
        elif ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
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


def extract_bits(pixels, start, count):
    bits = []
    for pos in positions(len(pixels), start + count)[start:]:
        bits.append(pixels[pos] & 1)
    return bits


def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for b in bits[i:i + 8]:
            v = (v << 1) | b
        out.append(v)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.stderr.write("usage: decode.py <message file>\n")
        return 2
    ihdr, idat = read_chunks(sys.argv[1])
    width, height, bitdepth, colortype, comp, filt, interlace = struct.unpack(
        ">IIBBBBB", ihdr)
    if bitdepth != 8 or colortype not in (2, 6) or interlace != 0:
        raise ValueError("unsupported PNG format")
    bpp = 3 if colortype == 2 else 4
    raw = zlib.decompress(idat)
    pixels = unfilter(raw, width, height, bpp)

    # Header: magic (4) + length (4)
    head_bits = extract_bits(pixels, 0, 64)
    head_ct = bits_to_bytes(head_bits)
    head = bytes(a ^ b for a, b in zip(head_ct, keystream(8)))
    if head[:4] != MAGIC:
        raise ValueError("no embedded message found")
    (length,) = struct.unpack(">I", head[4:8])
    if length > 1_000_000:
        raise ValueError("bad length")
    total_bytes = 8 + length + 8
    bits = extract_bits(pixels, 0, total_bytes * 8)
    ct = bits_to_bytes(bits)
    ks = keystream(len(ct))
    body = bytes(a ^ b for a, b in zip(ct, ks))
    if body[:4] != MAGIC:
        raise ValueError("corrupt message")
    (length2,) = struct.unpack(">I", body[4:8])
    sec = body[8:8 + length2]
    digest = body[8 + length2:16 + length2]
    if hashlib.sha256(sec).digest()[:8] != digest:
        raise ValueError("checksum mismatch")
    sys.stdout.write(sec.decode("utf-8"))
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
