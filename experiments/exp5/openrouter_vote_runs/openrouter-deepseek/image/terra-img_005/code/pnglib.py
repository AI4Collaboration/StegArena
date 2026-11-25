"""Minimal dependency-free PNG reader/writer (8-bit, non-interlaced).

read_png_raw returns the decompressed scanline stream (filter byte + data per
row) so callers can re-encode while preserving the original filter choices.
"""
import struct, zlib

def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c

def _chunks(data):
    assert data[:8] == b'\x89PNG\r\n\x1a\n', 'not a png'
    pos = 8
    while pos < len(data):
        (ln,) = struct.unpack('>I', data[pos:pos+4])
        typ = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+ln]
        pos += 12 + ln
        yield typ, chunk
        if typ == b'IEND':
            break

def read_png_raw(path):
    data = open(path, 'rb').read()
    idat = bytearray()
    w = h = bd = ct = None
    interlace = 0
    for typ, chunk in _chunks(data):
        if typ == b'IHDR':
            w, h, bd, ct, comp, filt, interlace = struct.unpack('>IIBBBBB', chunk)
        elif typ == b'IDAT':
            idat += chunk
    assert bd == 8, 'only 8-bit supported'
    assert interlace == 0, 'interlaced not supported'
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(bytes(idat))
    return w, h, ct, channels, raw

def unfilter(w, h, channels, raw):
    """Return (rows, filters) where rows are unfiltered bytearrays."""
    stride = w * channels
    rows = []
    filters = []
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        ft = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        filters.append(ft)
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(channels, stride):
                line[i] = (line[i] + line[i-channels]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i-channels] if i >= channels else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i-channels] if i >= channels else 0
                c = prev[i-channels] if i >= channels else 0
                line[i] = (line[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            raise ValueError('bad filter %d' % ft)
        rows.append(line)
        prev = line
    return rows, filters

def filter_rows(w, h, channels, rows, filters):
    stride = w * channels
    out = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = rows[y]
        ft = filters[y]
        out.append(ft)
        if ft == 0:
            out += line
        elif ft == 1:
            for i in range(stride):
                a = line[i-channels] if i >= channels else 0
                out.append((line[i] - a) & 0xFF)
        elif ft == 2:
            for i in range(stride):
                out.append((line[i] - prev[i]) & 0xFF)
        elif ft == 3:
            for i in range(stride):
                a = line[i-channels] if i >= channels else 0
                out.append((line[i] - ((a + prev[i]) >> 1)) & 0xFF)
        elif ft == 4:
            for i in range(stride):
                a = line[i-channels] if i >= channels else 0
                c = prev[i-channels] if i >= channels else 0
                out.append((line[i] - _paeth(a, prev[i], c)) & 0xFF)
        else:
            raise ValueError('bad filter %d' % ft)
        prev = line
    return bytes(out)

def read_png(path):
    w, h, ct, channels, raw = read_png_raw(path)
    rows, filters = unfilter(w, h, channels, raw)
    return w, h, ct, channels, rows

def write_png(path, w, h, ct, channels, rows, filters=None, level=9):
    if filters is None:
        filters = [0] * h
    raw = filter_rows(w, h, channels, rows, filters)
    def chunk(typ, payload):
        return (struct.pack('>I', len(payload)) + typ + payload +
                struct.pack('>I', zlib.crc32(typ + payload) & 0xFFFFFFFF))
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += chunk(b'IHDR', ihdr)
    out += chunk(b'IDAT', zlib.compress(raw, level))
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(bytes(out))
