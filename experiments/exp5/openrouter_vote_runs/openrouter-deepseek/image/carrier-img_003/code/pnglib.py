"""Minimal PNG (8-bit RGB/RGBA/gray) reader/writer that preserves filter types."""
import struct
import zlib

SIG = b"\x89PNG\r\n\x1a\n"


def parse(data):
    assert data[:8] == SIG, "not a PNG"
    i = 8
    chunks = []
    while i < len(data):
        ln = struct.unpack(">I", data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        chunks.append([typ, body])
        i += 12 + ln
    return chunks


def make_chunk(typ, body):
    return struct.pack(">I", len(body)) + typ + body + struct.pack(">I", zlib.crc32(typ + body) & 0xFFFFFFFF)


def serialize(chunks):
    return SIG + b"".join(make_chunk(t, b) for t, b in chunks)


def unfilter(raw, w, h, bpp):
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    filters = []
    for y in range(h):
        ft = raw[pos]
        pos += 1
        filters.append(ft)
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
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        else:
            raise ValueError("bad filter %d" % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return out, filters


def refilter(pix, w, h, bpp, filters):
    stride = w * bpp
    out = bytearray()
    prev = bytes(stride)
    for y in range(h):
        line = pix[y * stride:(y + 1) * stride]
        ft = filters[y]
        out.append(ft)
        if ft == 0:
            out += line
        elif ft == 1:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                out.append((line[i] - a) & 0xFF)
        elif ft == 2:
            for i in range(stride):
                out.append((line[i] - prev[i]) & 0xFF)
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                out.append((line[i] - ((a + prev[i]) >> 1)) & 0xFF)
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                out.append((line[i] - pr) & 0xFF)
        prev = bytes(line)
    return bytes(out)


def load(path):
    """Return (w, h, bpp, pixels, filters, chunks)."""
    chunks = parse(open(path, "rb").read())
    ihdr = chunks[0][1]
    w, h, bd, ct, cm, fm, im = struct.unpack(">IIBBBBB", ihdr)
    if bd != 8 or ct not in (0, 2, 4, 6) or im != 0:
        raise SystemExit("unsupported PNG format")
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    idat = b"".join(b for t, b in chunks if t == b"IDAT")
    raw = zlib.decompress(idat)
    pix, filters = unfilter(raw, w, h, bpp)
    return w, h, bpp, pix, filters, chunks


def save(path, w, h, bpp, pix, filters, chunks, level=9):
    ct = {1: 0, 3: 2, 2: 4, 4: 6}[bpp]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0)
    raw = refilter(pix, w, h, bpp, filters)
    comp = zlib.compress(raw, level)
    out = [[b"IHDR", ihdr]]
    for t, b in chunks[1:]:
        if t in (b"IDAT", b"IEND"):
            continue
        out.append([t, b])
    step = 65536
    for i in range(0, len(comp), step):
        out.append([b"IDAT", comp[i:i + step]])
    out.append([b"IEND", b""])
    open(path, "wb").write(serialize(out))
