"""Minimal pure-Python PNG (8-bit, non-interlaced) reader/writer."""
import struct, zlib

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', 'not a PNG'
    i = 8
    idat = bytearray()
    ihdr = None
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
    assert depth == 8 and inter == 0, 'unsupported PNG'
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(bytes(idat))
    stride = w * ch
    out = bytearray(h * stride)
    filters = []
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        filters.append(ft)
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if ft == 0:
            pass
        elif ft == 1:
            for x in range(ch, stride):
                line[x] = (line[x] + line[x-ch]) & 0xFF
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ft == 3:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            for x in range(stride):
                a = line[x-ch] if x >= ch else 0
                b = prev[x]
                c = prev[x-ch] if x >= ch else 0
                p = a + b - c
                pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        else:
            raise ValueError('bad filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, ch, out, filters

def _filter_row(ft, line, prev, ch):
    stride = len(line)
    out = bytearray(stride)
    if ft == 0:
        out[:] = line
    elif ft == 1:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - a) & 0xFF
    elif ft == 2:
        for x in range(stride):
            out[x] = (line[x] - prev[x]) & 0xFF
    elif ft == 3:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - ((a + prev[x]) >> 1)) & 0xFF
    elif ft == 4:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            b = prev[x]
            c = prev[x-ch] if x >= ch else 0
            p = a + b - c
            pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            out[x] = (line[x] - pr) & 0xFF
    else:
        raise ValueError('bad filter')
    return out

def write_png(path, w, h, ch, pixels, filters=None, level=9):
    ctype = {1: 0, 2: 4, 3: 2, 4: 6}[ch]
    stride = w * ch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        ft = 0 if filters is None else filters[y]
        raw.append(ft)
        raw += _filter_row(ft, line, prev, ch)
        prev = line
    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ctype, 0, 0, 0)
    comp = zlib.compress(bytes(raw), level)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(chunk(b'IHDR', ihdr))
        f.write(chunk(b'IDAT', comp))
        f.write(chunk(b'IEND', b''))
