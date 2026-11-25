"""Minimal dependency-free PNG reader/writer (8-bit RGB/RGBA, non-interlaced)."""
import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def _chunks(data):
    i = 8
    while i < len(data):
        (ln,) = struct.unpack(">I", data[i:i + 4])
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        yield typ, body
        i += 12 + ln


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == SIG, "not a png"
    idat = []
    ihdr = None
    for typ, body in _chunks(data):
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat.append(body)
    w, h, depth, ctype, comp, filt, inter = ihdr
    assert depth == 8 and comp == 0 and filt == 0 and inter == 0, "unsupported png"
    assert ctype in (2, 6), "unsupported colour type"
    bpp = 3 if ctype == 2 else 4
    raw = zlib.decompress(b"".join(idat))
    stride = w * bpp
    rows = []
    prev = bytearray(stride)
    pos = 0
    for _ in range(h):
        f = raw[pos]
        line = bytearray(raw[pos + 1:pos + 1 + stride])
        pos += 1 + stride
        unfilter(f, line, prev, bpp)
        rows.append(bytes(line))
        prev = line
    return w, h, bpp, rows


def unfilter(f, line, prev, bpp):
    n = len(line)
    if f == 0:
        return
    if f == 1:
        for i in range(bpp, n):
            line[i] = (line[i] + line[i - bpp]) & 0xFF
    elif f == 2:
        for i in range(n):
            line[i] = (line[i] + prev[i]) & 0xFF
    elif f == 3:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif f == 4:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            line[i] = (line[i] + pr) & 0xFF
    else:
        raise ValueError("bad filter %d" % f)


def filter_row(f, line, prev, bpp):
    n = len(line)
    out = bytearray(n)
    if f == 0:
        out[:] = line
    elif f == 1:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            out[i] = (line[i] - a) & 0xFF
    elif f == 2:
        for i in range(n):
            out[i] = (line[i] - prev[i]) & 0xFF
    elif f == 3:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            out[i] = (line[i] - ((a + prev[i]) >> 1)) & 0xFF
    elif f == 4:
        for i in range(n):
            a = line[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            out[i] = (line[i] - pr) & 0xFF
    else:
        raise ValueError("bad filter %d" % f)
    return out


def cost(buf):
    return sum(b if b < 128 else 256 - b for b in buf)


def rank_filters(line, prev, bpp):
    costs = []
    for f in range(5):
        costs.append(cost(filter_row(f, line, prev, bpp)))
    return sorted(range(5), key=lambda f: (costs[f], f))


def write_png(path, w, h, bpp, raw_rows, level=1):
    ctype = 2 if bpp == 3 else 6
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0)
    comp = zlib.compress(bytes(raw_rows), level)
    out = bytearray(SIG)
    for typ, body in ((b"IHDR", ihdr), (b"IDAT", comp), (b"IEND", b"")):
        out += struct.pack(">I", len(body)) + typ + body
        out += struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF)
    open(path, "wb").write(bytes(out))
