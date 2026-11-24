"""Minimal dependency-free PNG (8-bit RGB/RGBA/gray) reader/writer."""
import struct, zlib

def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc: return a
    if pb <= pc: return b
    return c

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', 'not a PNG'
    i = 8; idat = bytearray(); ihdr = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        data = d[i+8:i+8+ln]
        if typ == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', data)
        elif typ == b'IDAT':
            idat += data
        elif typ == b'IEND':
            break
        i += 12 + ln
    w, h, depth, ctype, comp, filt, inter = ihdr
    assert depth == 8 and inter == 0, 'only 8-bit non-interlaced supported'
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(bytes(idat))
    stride = w * ch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        ft = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        if ft == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x-ch]) & 255
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif ft == 3:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                c = prev[x-ch] if x >= ch else 0
                line[x] = (line[x] + _paeth(a, prev[x], c)) & 255
        elif ft != 0:
            raise ValueError('bad filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, ch, out

def _filter_row(ft, line, prev, ch):
    n = len(line)
    out = bytearray(n)
    if ft == 0:
        out[:] = line
    elif ft == 1:
        for x in range(n):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - a) & 255
    elif ft == 2:
        for x in range(n):
            out[x] = (line[x] - prev[x]) & 255
    elif ft == 3:
        for x in range(n):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - ((a + prev[x]) >> 1)) & 255
    else:
        for x in range(n):
            a = line[x-ch] if x >= ch else 0
            c = prev[x-ch] if x >= ch else 0
            out[x] = (line[x] - _paeth(a, prev[x], c)) & 255
    return out

def _score(b):
    s = 0
    for v in b:
        s += v if v < 128 else 256 - v
    return s

def write_png(path, w, h, ch, pixels, level=9):
    ctype = {1: 0, 3: 2, 2: 4, 4: 6}[ch]
    stride = w * ch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        best_ft = 0; best = None; best_s = None
        for ft in range(5):
            f = _filter_row(ft, line, prev, ch)
            s = _score(f)
            if best_s is None or s < best_s:
                best_s = s; best_ft = ft; best = f
        raw.append(best_ft)
        raw += best
        prev = line
    comp = zlib.compress(bytes(raw), level)
    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ctype, 0, 0, 0)
    out = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    open(path, 'wb').write(out)
