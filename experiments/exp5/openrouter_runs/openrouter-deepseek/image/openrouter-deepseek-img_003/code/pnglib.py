"""Minimal pure-stdlib PNG reader/writer (8-bit, non-interlaced)."""
import struct, zlib

def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc: return a
    if pb <= pc: return b
    return c

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', 'not a png'
    i = 8
    idat = bytearray()
    w = h = bd = ct = il = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        data = d[i+8:i+8+ln]
        i += 12 + ln
        if typ == b'IHDR':
            w, h, bd, ct, cm, fm, il = struct.unpack('>IIBBBBB', data)
        elif typ == b'IDAT':
            idat += data
        elif typ == b'IEND':
            break
    assert bd == 8 and il == 0, 'only 8-bit non-interlaced supported'
    assert ct in (0, 2, 4, 6), 'unsupported color type'
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(bytes(idat))
    stride = w * nch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if ft == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x-nch]) & 255
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                c = prev[x-nch] if x >= nch else 0
                line[x] = (line[x] + _paeth(a, prev[x], c)) & 255
        elif ft != 0:
            raise ValueError('bad filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, ct, bytes(out)

_ABS = bytes(abs(i - 256 if i > 127 else i) for i in range(256))

def _filt(ft, row, prev, bpp):
    n = len(row)
    if ft == 0:
        return row
    if ft == 1:
        return bytes((row[i] - (row[i-bpp] if i >= bpp else 0)) & 255 for i in range(n))
    if ft == 2:
        return bytes((a - b) & 255 for a, b in zip(row, prev))
    if ft == 3:
        out = bytearray(n)
        for i in range(n):
            a = row[i-bpp] if i >= bpp else 0
            out[i] = (row[i] - ((a + prev[i]) >> 1)) & 255
        return bytes(out)
    out = bytearray(n)
    for i in range(n):
        a = row[i-bpp] if i >= bpp else 0
        c = prev[i-bpp] if i >= bpp else 0
        out[i] = (row[i] - _paeth(a, prev[i], c)) & 255
    return bytes(out)

def write_png(path, w, h, ct, pixels, adaptive=True):
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    stride = w * nch
    raw = bytearray()
    prev = bytes(stride)
    for y in range(h):
        row = pixels[y*stride:(y+1)*stride]
        if adaptive:
            best = None
            for ft in (0, 1, 2, 3, 4):
                f = _filt(ft, row, prev, nch)
                sc = sum(f.translate(_ABS))
                if best is None or sc < best[0]:
                    best = (sc, ft, f)
            raw.append(best[1]); raw += best[2]
        else:
            raw.append(0); raw += row
        prev = row
    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
    open(path, 'wb').write(out)
