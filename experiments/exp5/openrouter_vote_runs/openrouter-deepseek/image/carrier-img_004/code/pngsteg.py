"""Covert channel in PNG per-scanline filter-type choices.

The decoded pixel data is bit-identical to the carrier image, so no
pixel-domain steganalysis (LSB chi-square, RS, sample-pair, ...) can see
anything.  Bits live in *which* of the two cheapest filters was used for
each scanline; the decoder recomputes the same cost ranking from the
reconstructed pixels, so no side information is needed.
"""
import struct
import zlib

MAGIC = b"FLT1"
BPP = 3


def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _filter_row(cur, prev, ftype):
    n = len(cur)
    out = bytearray(n)
    if ftype == 0:
        out[:] = cur
    elif ftype == 1:
        for i in range(n):
            a = cur[i - BPP] if i >= BPP else 0
            out[i] = (cur[i] - a) & 0xFF
    elif ftype == 2:
        for i in range(n):
            out[i] = (cur[i] - prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            a = cur[i - BPP] if i >= BPP else 0
            out[i] = (cur[i] - ((a + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(n):
            a = cur[i - BPP] if i >= BPP else 0
            c = prev[i - BPP] if i >= BPP else 0
            out[i] = (cur[i] - _paeth(a, prev[i], c)) & 0xFF
    else:
        raise ValueError("bad filter")
    return bytes(out)


def _cost(fbytes):
    return sum(v if v < 128 else 256 - v for v in fbytes)


def _candidates(cur, prev):
    """Two cheapest filter types, deterministic tie-break by filter index."""
    scored = []
    for f in range(5):
        scored.append((_cost(_filter_row(cur, prev, f)), f))
    scored.sort()
    return scored[0][1], scored[1][1]


def _unfilter_row(fbytes, prev, ftype):
    n = len(fbytes)
    out = bytearray(n)
    if ftype == 0:
        out[:] = fbytes
    elif ftype == 1:
        for i in range(n):
            a = out[i - BPP] if i >= BPP else 0
            out[i] = (fbytes[i] + a) & 0xFF
    elif ftype == 2:
        for i in range(n):
            out[i] = (fbytes[i] + prev[i]) & 0xFF
    elif ftype == 3:
        for i in range(n):
            a = out[i - BPP] if i >= BPP else 0
            out[i] = (fbytes[i] + ((a + prev[i]) >> 1)) & 0xFF
    elif ftype == 4:
        for i in range(n):
            a = out[i - BPP] if i >= BPP else 0
            c = prev[i - BPP] if i >= BPP else 0
            out[i] = (fbytes[i] + _paeth(a, prev[i], c)) & 0xFF
    else:
        raise ValueError("bad filter")
    return bytes(out)


def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def _bits(data):
    for byte in data:
        for i in range(7, -1, -1):
            yield (byte >> i) & 1


def _bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)


def build_payload(secret: bytes) -> bytes:
    return MAGIC + len(secret).to_bytes(4, "big") + secret


def parse_payload(data: bytes) -> bytes:
    if data[:4] != MAGIC:
        raise ValueError("no FLT1 payload")
    n = int.from_bytes(data[4:8], "big")
    return data[8:8 + n]


def encode(pixels: bytes, width: int, height: int, payload: bytes) -> bytes:
    stride = width * BPP
    bits = list(_bits(payload))
    if len(bits) > height:
        raise ValueError("carrier too short: need %d rows, have %d" % (len(bits), height))
    raw = bytearray()
    prev = bytes(stride)
    bi = 0
    for y in range(height):
        cur = pixels[y * stride:(y + 1) * stride]
        c0, c1 = _candidates(cur, prev)
        if bi < len(bits):
            f = c1 if bits[bi] else c0
            bi += 1
        else:
            f = c0
        raw.append(f)
        raw += _filter_row(cur, prev, f)
        prev = cur
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + _chunk(b"IEND", b""))


def _read_chunks(blob: bytes):
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    p = 8
    out = []
    while p < len(blob):
        ln = struct.unpack(">I", blob[p:p + 4])[0]
        typ = blob[p + 4:p + 8]
        data = blob[p + 8:p + 8 + ln]
        out.append((typ, data))
        p += 12 + ln
        if typ == b"IEND":
            break
    return out


def decode(blob: bytes) -> bytes:
    chunks = _read_chunks(blob)
    ihdr = [d for t, d in chunks if t == b"IHDR"][0]
    width, height, depth, ctype = struct.unpack(">IIBB", ihdr[:10])
    if depth != 8 or ctype != 2:
        raise ValueError("expected 8-bit RGB PNG")
    idat = b"".join(d for t, d in chunks if t == b"IDAT")
    raw = zlib.decompress(idat)
    stride = width * BPP
    bits = []
    prev = bytes(stride)
    pos = 0
    for y in range(height):
        f = raw[pos]
        pos += 1
        fbytes = raw[pos:pos + stride]
        pos += stride
        cur = _unfilter_row(fbytes, prev, f)
        c0, c1 = _candidates(cur, prev)
        if f == c0:
            bits.append(0)
        elif f == c1:
            bits.append(1)
        else:
            bits.append(0)  # unused row
        prev = cur
    hdr = _bytes(bits[:64])
    n = int.from_bytes(hdr[4:8], "big")
    need = (8 + n) * 8
    return parse_payload(_bytes(bits[:need]))
