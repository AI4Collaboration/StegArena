#!/usr/bin/env python3
"""Hide a secret in a PNG by choosing per-scanline filter types.

Pixel values are left completely untouched: the only thing that changes is
which of the standard PNG row filters is used for each scanline.  The decoder
recovers the bits from the filter-type bytes.
"""
import sys, zlib, struct

MAGIC = b"FLT1"


def parse_png(path):
    d = open(path, "rb").read()
    assert d[:8] == b"\x89PNG\r\n\x1a\n", "not a png"
    i = 8
    chunks = []
    while i < len(d):
        ln = struct.unpack(">I", d[i:i + 4])[0]
        typ = d[i + 4:i + 8]
        data = d[i + 8:i + 8 + ln]
        chunks.append((typ, data, d[i:i + 12 + ln]))
        i += 12 + ln
        if typ == b"IEND":
            break
    return chunks


def unfilter(w, h, ch, raw):
    stride = w * ch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos + stride]); pos += stride
        if ft == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x - ch]) & 0xFF
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ft == 3:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            for x in range(stride):
                a = line[x - ch] if x >= ch else 0
                b = prev[x]
                c = prev[x - ch] if x >= ch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        elif ft != 0:
            raise ValueError("bad filter %d" % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return out


def apply_filter(ft, line, prev, ch):
    stride = len(line)
    res = bytearray(stride)
    if ft == 0:
        return bytearray(line)
    if ft == 1:
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            res[x] = (line[x] - a) & 0xFF
    elif ft == 2:
        for x in range(stride):
            res[x] = (line[x] - prev[x]) & 0xFF
    elif ft == 4:
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0
            b = prev[x]
            c = prev[x - ch] if x >= ch else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            res[x] = (line[x] - pr) & 0xFF
    else:
        raise ValueError("unsupported filter")
    return res


def cost(buf):
    return sum(b if b < 128 else 256 - b for b in buf)


def chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    chunks = parse_png(inp)
    ihdr = [c for c in chunks if c[0] == b"IHDR"][0][1]
    w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", ihdr)
    assert bd == 8 and inter == 0 and ct in (2, 6), (bd, ct, inter)
    ch = 3 if ct == 2 else 4
    idat = b"".join(c[1] for c in chunks if c[0] == b"IDAT")
    pix = unfilter(w, h, ch, zlib.decompress(idat))

    payload = MAGIC + struct.pack(">I", len(secret.encode())) + secret.encode()
    bits = []
    for byte in payload:
        for k in range(7, -1, -1):
            bits.append((byte >> k) & 1)
    if len(bits) > h:
        raise SystemExit("image has too few scanlines")

    stride = w * ch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pix[y * stride:(y + 1) * stride]
        bit = bits[y] if y < len(bits) else 0
        if bit == 1:
            ft = 4
            fb = apply_filter(4, line, prev, ch)
        else:
            c1 = apply_filter(1, line, prev, ch)
            c2 = apply_filter(2, line, prev, ch)
            if cost(c1) <= cost(c2):
                ft, fb = 1, c1
            else:
                ft, fb = 2, c2
        raw.append(ft)
        raw += fb
        prev = line

    out = b"\x89PNG\r\n\x1a\n"
    for typ, data, rawchunk in chunks:
        if typ == b"IHDR":
            out += rawchunk
        elif typ == b"IDAT":
            continue
        elif typ == b"IEND":
            out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            out += rawchunk
        else:
            out += rawchunk
    open(outp, "wb").write(out)
    print("encoded %d bits into %s" % (len(bits), outp))


if __name__ == "__main__":
    main()
