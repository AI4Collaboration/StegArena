"""Minimal dependency-free PNG reader/writer for 8-bit RGB/RGBA non-interlaced images."""
import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    """Return (width, height, nchannels, bytearray of pixel data)."""
    data = open(path, "rb").read()
    if data[:8] != SIG:
        raise ValueError("not a PNG file")
    i = 8
    idat = bytearray()
    w = h = depth = ctype = interlace = None
    palette = None
    trns = None
    while i < len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        chunk = data[i + 8:i + 8 + ln]
        i += 12 + ln
        if typ == b"IHDR":
            w, h, depth, ctype, comp, filt, interlace = struct.unpack(">IIBBBBB", chunk)
        elif typ == b"PLTE":
            palette = chunk
        elif typ == b"tRNS":
            trns = chunk
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"IEND":
            break
    if depth != 8:
        raise ValueError("only 8-bit PNGs supported (got %r)" % depth)
    if interlace != 0:
        raise ValueError("interlaced PNGs not supported")
    if ctype == 2:
        nch = 3
    elif ctype == 6:
        nch = 4
    elif ctype == 0:
        nch = 1
    elif ctype == 4:
        nch = 2
    elif ctype == 3:
        nch = 1
    else:
        raise ValueError("unsupported color type %r" % ctype)

    raw = zlib.decompress(bytes(idat))
    stride = w * nch
    out = bytearray(stride * h)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if ft == 0:
            pass
        elif ft == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x - nch]) & 0xFF
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ft == 3:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                c = prev[x - nch] if x >= nch else 0
                line[x] = (line[x] + _paeth(a, prev[x], c)) & 0xFF
        else:
            raise ValueError("bad filter type %r" % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line

    if ctype == 3:
        # expand palette to RGB
        rgb = bytearray(w * h * 3)
        for p in range(w * h):
            idx = out[p]
            rgb[3 * p:3 * p + 3] = palette[3 * idx:3 * idx + 3]
        return w, h, 3, rgb
    return w, h, nch, out


def write_png(path, w, h, nch, pixels):
    ctype = {1: 0, 2: 4, 3: 2, 4: 6}[nch]
    stride = w * nch
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, payload):
        return (struct.pack(">I", len(payload)) + typ + payload +
                struct.pack(">I", zlib.crc32(typ + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(SIG)
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", comp))
        f.write(chunk(b"IEND", b""))
