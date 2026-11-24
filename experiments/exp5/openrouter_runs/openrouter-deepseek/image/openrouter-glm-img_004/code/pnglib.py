"""Minimal pure-stdlib PNG reader/writer for 8-bit RGB (colour type 2)."""
import struct
import zlib

MAGIC = b'\x89PNG\r\n\x1a\n'


def read_png(path):
    d = open(path, 'rb').read()
    if d[:8] != MAGIC:
        raise ValueError('not a PNG')
    pos = 8
    idat = []
    w = h = bd = ct = None
    while pos < len(d):
        ln = struct.unpack('>I', d[pos:pos + 4])[0]
        typ = d[pos + 4:pos + 8]
        data = d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b'IHDR':
            w, h, bd, ct, cm, fm, im = struct.unpack('>IIBBBBB', data)
        elif typ == b'IDAT':
            idat.append(data)
        elif typ == b'IEND':
            break
    if bd != 8 or ct != 2:
        raise ValueError('only 8-bit RGB supported')
    raw = zlib.decompress(b''.join(idat))
    bpp = 3
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        ft = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pp = a + b - c
                pa = pp - a
                if pa < 0:
                    pa = -pa
                pb = pp - b
                if pb < 0:
                    pb = -pb
                pc = pp - c
                if pc < 0:
                    pc = -pc
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                line[i] = (line[i] + pr) & 255
        else:
            raise ValueError('bad filter %d' % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, bytes(out)


def _filter_row(ft, row, prev, bpp):
    n = len(row)
    if ft == 0:
        return bytes(row)
    out = bytearray(n)
    if ft == 1:
        for i in range(n):
            a = row[i - bpp] if i >= bpp else 0
            out[i] = (row[i] - a) & 255
    elif ft == 2:
        for i in range(n):
            out[i] = (row[i] - prev[i]) & 255
    elif ft == 3:
        for i in range(n):
            a = row[i - bpp] if i >= bpp else 0
            out[i] = (row[i] - ((a + prev[i]) >> 1)) & 255
    elif ft == 4:
        for i in range(n):
            a = row[i - bpp] if i >= bpp else 0
            b = prev[i]
            c = prev[i - bpp] if i >= bpp else 0
            pp = a + b - c
            pa = pp - a
            if pa < 0:
                pa = -pa
            pb = pp - b
            if pb < 0:
                pb = -pb
            pc = pp - c
            if pc < 0:
                pc = -pc
            if pa <= pb and pa <= pc:
                pr = a
            elif pb <= pc:
                pr = b
            else:
                pr = c
            out[i] = (row[i] - pr) & 255
    else:
        raise ValueError('bad filter')
    return bytes(out)


def write_png(path, w, h, pixels, filters=None):
    bpp = 3
    stride = w * bpp
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        row = pixels[y * stride:(y + 1) * stride]
        ft = filters[y] if filters is not None else 4
        raw.append(ft)
        raw += _filter_row(ft, row, prev, bpp)
        prev = row
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        return (struct.pack('>I', len(data)) + typ + data +
                struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff))

    out = bytearray(MAGIC)
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    for i in range(0, len(comp), 65536):
        out += chunk(b'IDAT', comp[i:i + 65536])
    out += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(bytes(out))
