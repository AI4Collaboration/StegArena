"""Minimal pure-stdlib PNG reader/writer for 8-bit RGB/RGBA images.

Supports per-row filter selection via a callback so that the choice of
filter type can be used as a side channel (pixels stay untouched).
"""
import struct, zlib

def _chunks(data):
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a png"
    i = 8
    while i < len(data):
        (ln,) = struct.unpack(">I", data[i:i+4])
        typ = data[i+4:i+8]
        body = data[i+8:i+8+ln]
        yield typ, body
        i += 12 + ln
        if typ == b"IEND":
            break

def read_png(path):
    data = open(path, "rb").read()
    idat = bytearray()
    w = h = depth = ctype = None
    for typ, body in _chunks(data):
        if typ == b"IHDR":
            w, h, depth, ctype, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            if depth != 8 or ctype not in (2, 6) or inter != 0:
                raise ValueError("unsupported png format")
        elif typ == b"IDAT":
            idat += body
    nch = 3 if ctype == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = w * nch
    out = bytearray(h * stride)
    filters = []
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        f = raw[pos]; pos += 1
        filters.append(f)
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if f == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x-nch]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                b = prev[x]
                c = prev[x-nch] if x >= nch else 0
                p = a + b - c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        elif f != 0:
            raise ValueError("bad filter")
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, nch, out, filters

def filter_row(line, prev, bpp, f):
    stride = len(line)
    out = bytearray(stride)
    if f == 0:
        out[:] = line
    elif f == 1:
        for x in range(stride):
            a = line[x-bpp] if x >= bpp else 0
            out[x] = (line[x] - a) & 255
    elif f == 2:
        for x in range(stride):
            out[x] = (line[x] - prev[x]) & 255
    elif f == 3:
        for x in range(stride):
            a = line[x-bpp] if x >= bpp else 0
            out[x] = (line[x] - ((a + prev[x]) >> 1)) & 255
    else:
        for x in range(stride):
            a = line[x-bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x-bpp] if x >= bpp else 0
            p = a + b - c
            pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            out[x] = (line[x] - pr) & 255
    return out

def row_costs(line, prev, bpp):
    """Cost of each filter type for this row, as (cost, filter) sorted."""
    res = []
    for f in range(5):
        out = filter_row(line, prev, bpp, f)
        s = 0
        for v in out:
            s += v if v < 128 else 256 - v
        res.append((s, f))
    res.sort()
    return res

def candidate_filters(line, prev, bpp):
    """The two cheapest filters, deterministic order (cheapest first)."""
    c = row_costs(line, prev, bpp)
    return c[0][1], c[1][1]

def write_png(path, w, h, nch, pixels, filter_chooser=None):
    """filter_chooser(y, line, prev, bpp) -> filter type, or None for adaptive."""
    stride = w * nch
    bpp = nch
    raw = bytearray()
    prev = bytes(stride)
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        if filter_chooser is None:
            f = row_costs(line, prev, bpp)[0][1]
        else:
            f = filter_chooser(y, line, prev, bpp)
        raw.append(f)
        raw += filter_row(line, prev, bpp, f)
        prev = line
    def chunk(typ, body):
        return (struct.pack(">I", len(body)) + typ + body +
                struct.pack(">I", zlib.crc32(typ + body) & 0xffffffff))
    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2 if nch == 3 else 6, 0, 0, 0))
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    open(path, "wb").write(out)
