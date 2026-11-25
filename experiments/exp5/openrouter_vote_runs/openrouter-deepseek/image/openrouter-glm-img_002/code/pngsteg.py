import struct, zlib
import numpy as np

MAGIC = b"STG2"


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos = 8
    chunks = []
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        crc = data[pos+8+ln:pos+12+ln]
        chunks.append((typ, body, crc))
        pos += 12 + ln
    return chunks


def write_png(path, chunks):
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    for typ, body, crc in chunks:
        out += struct.pack(">I", len(body)) + typ + body + crc
    open(path, "wb").write(bytes(out))


def ihdr_info(chunks):
    for typ, body, crc in chunks:
        if typ == b"IHDR":
            w, h, bd, ct, comp, filt, inter = struct.unpack(">IIBBBBB", body)
            return w, h, bd, ct, inter
    raise ValueError("no IHDR")


def get_idat(chunks):
    return b"".join(body for typ, body, crc in chunks if typ == b"IDAT")


def set_idat(chunks, new_idat, level=6):
    comp = zlib.compress(new_idat, level)
    out = []
    placed = False
    for typ, body, crc in chunks:
        if typ == b"IDAT":
            if not placed:
                out.append((b"IDAT", comp, struct.pack(">I", zlib.crc32(b"IDAT" + comp) & 0xffffffff)))
                placed = True
            continue
        out.append((typ, body, crc))
    return out


def paeth_pred(a, b, c):
    a = a.astype(np.int32); b = b.astype(np.int32); c = c.astype(np.int32)
    p = a + b - c
    pa = np.abs(p - a); pb = np.abs(p - b); pc = np.abs(p - c)
    return np.where((pa <= pb) & (pa <= pc), a, np.where(pb <= pc, b, c))


def unfilter(raw, w, h, bpp):
    stride = w * bpp
    rows = np.zeros((h, stride), dtype=np.uint8)
    prev = np.zeros(stride, dtype=np.uint8)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = np.frombuffer(raw[pos:pos+stride], dtype=np.uint8).astype(np.int32).copy()
        pos += stride
        if ft == 0:
            cur = line
        elif ft == 1:
            cur = line.copy()
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i-bpp]) & 0xff
        elif ft == 2:
            cur = (line + prev.astype(np.int32)) & 0xff
        elif ft == 3:
            cur = line.copy()
            p = prev.astype(np.int32)
            for i in range(stride):
                left = cur[i-bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + int(p[i])) >> 1)) & 0xff
        elif ft == 4:
            cur = line.copy()
            p = prev.astype(np.int32)
            for i in range(stride):
                a = int(cur[i-bpp]) if i >= bpp else 0
                b = int(p[i])
                c = int(p[i-bpp]) if i >= bpp else 0
                cur[i] = (cur[i] + paeth_scalar(a, b, c)) & 0xff
        else:
            raise ValueError("bad filter %d" % ft)
        rows[y] = cur.astype(np.uint8)
        prev = rows[y]
    return rows


def paeth_scalar(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(cur, prev, bpp, ft):
    """Return filtered bytes (uint8 array) for row cur given prev row."""
    x = cur.astype(np.int32)
    p = prev.astype(np.int32)
    stride = x.size
    if ft == 0:
        out = x
    elif ft == 1:
        out = x.copy()
        out[bpp:] = (x[bpp:] - x[:-bpp]) & 0xff
    elif ft == 2:
        out = (x - p) & 0xff
    elif ft == 3:
        left = np.zeros(stride, dtype=np.int32)
        left[bpp:] = x[:-bpp]
        out = (x - ((left + p) >> 1)) & 0xff
    elif ft == 4:
        left = np.zeros(stride, dtype=np.int32)
        left[bpp:] = x[:-bpp]
        upleft = np.zeros(stride, dtype=np.int32)
        upleft[bpp:] = p[:-bpp]
        pred = paeth_pred(left, p, upleft)
        out = (x - pred) & 0xff
    else:
        raise ValueError("bad filter")
    return out.astype(np.uint8)


def row_cost(fb):
    return int(np.abs(fb.view(np.int8).astype(np.int32)).sum())


def costs_for_row(cur, prev, bpp):
    res = []
    for ft in range(5):
        fb = filter_row(cur, prev, bpp, ft)
        res.append((row_cost(fb), ft, fb))
    return res


def encode_bits(rows, w, h, bpp, bits):
    """Encode bits using filter-type choice, 1 bit per row."""
    stride = w * bpp
    out = bytearray()
    prev = np.zeros(stride, dtype=np.uint8)
    nbits = len(bits)
    for y in range(h):
        cur = rows[y]
        cs = costs_for_row(cur, prev, bpp)
        cs_sorted = sorted(cs, key=lambda t: (t[0], t[1]))
        cheap = cs_sorted[0][1]
        other = cs_sorted[1][1]
        if y < nbits:
            ft = cheap if bits[y] == 0 else other
        else:
            ft = cheap
        fb = filter_row(cur, prev, bpp, ft)
        out.append(ft)
        out += fb.tobytes()
        prev = cur
    return bytes(out)


def decode_bits(rows, w, h, bpp):
    stride = w * bpp
    bits = []
    prev = np.zeros(stride, dtype=np.uint8)
    for y in range(h):
        cur = rows[y]
        cs = costs_for_row(cur, prev, bpp)
        cs_sorted = sorted(cs, key=lambda t: (t[0], t[1]))
        cheap = cs_sorted[0][1]
        other = cs_sorted[1][1]
        # determine actual filter type from raw stream: recompute by matching
        # we need the actual ft; caller passes it via rows_ft
        bits.append((cheap, other))
        prev = cur
    return bits
