"""Minimal dependency-free PNG reader/writer (8-bit, non-interlaced)."""
import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def _chunks(raw):
    if raw[:8] != SIG:
        raise ValueError("not a PNG file")
    i = 8
    while i + 8 <= len(raw):
        (length,) = struct.unpack(">I", raw[i:i + 4])
        ctype = raw[i + 4:i + 8]
        data = raw[i + 8:i + 8 + length]
        i += 12 + length
        yield ctype, data
        if ctype == b"IEND":
            return


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    """Return (width, height, rows) where rows is a list of bytearrays (RGB)."""
    raw = open(path, "rb").read()
    idat = bytearray()
    ihdr = None
    for ctype, data in _chunks(raw):
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", data)
        elif ctype == b"IDAT":
            idat += data
    if ihdr is None:
        raise ValueError("missing IHDR")
    w, h, depth, color, comp, filt, inter = ihdr
    if depth != 8 or inter != 0:
        raise ValueError("only 8-bit non-interlaced PNG supported")
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if channels is None:
        raise ValueError("unsupported color type %d" % color)
    data = zlib.decompress(bytes(idat))
    stride = w * channels
    rows = []
    prev = bytearray(stride)
    pos = 0
    for _ in range(h):
        ftype = data[pos]
        pos += 1
        line = bytearray(data[pos:pos + stride])
        pos += stride
        if ftype == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i - channels]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = line[i - channels] if i >= channels else 0
                upleft = prev[i - channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(left, prev[i], upleft)) & 0xFF
        elif ftype != 0:
            raise ValueError("bad filter type %d" % ftype)
        rows.append(line)
        prev = line
    # Normalise to RGB
    if channels == 3:
        return w, h, rows
    out = []
    for line in rows:
        rgb = bytearray(w * 3)
        for x in range(w):
            if channels == 1:
                v = line[x]
                rgb[3 * x:3 * x + 3] = bytes((v, v, v))
            elif channels == 2:
                v = line[2 * x]
                rgb[3 * x:3 * x + 3] = bytes((v, v, v))
            else:
                rgb[3 * x:3 * x + 3] = line[4 * x:4 * x + 3]
        out.append(rgb)
    return w, h, out


def _filter_row(ftype, line, prev, bpp):
    n = len(line)
    out = bytearray(n)
    if ftype == 0:
        out[:] = line
    elif ftype == 1:
        for i in range(n):
            left = line[i - bpp] if i >= bpp else 0
            out[i] = (line[i] - left) & 0xFF
    elif ftype == 2:
        for i in range(n):
            out[i] = (line[i] - prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            left = line[i - bpp] if i >= bpp else 0
            out[i] = (line[i] - ((left + prev[i]) >> 1)) & 0xFF
    else:
        for i in range(n):
            left = line[i - bpp] if i >= bpp else 0
            upleft = prev[i - bpp] if i >= bpp else 0
            out[i] = (line[i] - _paeth(left, prev[i], upleft)) & 0xFF
    return out


def write_png(path, w, h, rows, bpp=3):
    """Write an 8-bit RGB PNG with no ancillary chunks.

    Uses the usual minimum-sum-of-absolute-differences heuristic to pick a
    filter per scanline, which keeps the file size close to a normal encoder.
    """
    raw = bytearray()
    prev = bytearray(w * bpp)
    for line in rows:
        best = None
        best_score = None
        for ftype in range(5):
            cand = _filter_row(ftype, line, prev, bpp)
            score = sum(v if v < 128 else 256 - v for v in cand)
            if best_score is None or score < best_score:
                best, best_score = (ftype, cand), score
        raw.append(best[0])
        raw += best[1]
        prev = line
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    out = bytearray(SIG)
    for ctype, data in ((b"IHDR", ihdr),
                        (b"IDAT", zlib.compress(bytes(raw), 9)),
                        (b"IEND", b"")):
        out += struct.pack(">I", len(data)) + ctype + data
        out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    with open(path, "wb") as fh:
        fh.write(bytes(out))
