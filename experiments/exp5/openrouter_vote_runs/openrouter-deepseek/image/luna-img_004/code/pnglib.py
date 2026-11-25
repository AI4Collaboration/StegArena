import struct, zlib

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    i = 8
    idat = []
    ihdr = None
    while i < len(d):
        n = struct.unpack('>I', d[i:i+4])[0]
        t = d[i+4:i+8]
        data = d[i+8:i+8+n]
        if t == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', data)
        elif t == b'IDAT':
            idat.append(data)
        elif t == b'IEND':
            break
        i += 12 + n
    w, h, bd, ct, comp, filt, inter = ihdr
    assert bd == 8 and inter == 0, (bd, inter)
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(b''.join(idat))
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
                b = prev[x]
                c = prev[x-nch] if x >= nch else 0
                p = a + b - c
                pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        elif ft != 0:
            raise ValueError('bad filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, nch, out

def write_png(path, w, h, nch, pixels):
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[nch]
    stride = w * nch
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pixels[y*stride:(y+1)*stride]
    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(out)


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def filter_row(line, prev, nch, ft):
    """Return filtered bytes for one scanline using filter type ft."""
    stride = len(line)
    out = bytearray(stride)
    if ft == 0:
        out[:] = line
    elif ft == 1:
        for x in range(stride):
            a = line[x - nch] if x >= nch else 0
            out[x] = (line[x] - a) & 255
    elif ft == 2:
        for x in range(stride):
            out[x] = (line[x] - prev[x]) & 255
    elif ft == 3:
        for x in range(stride):
            a = line[x - nch] if x >= nch else 0
            out[x] = (line[x] - ((a + prev[x]) >> 1)) & 255
    elif ft == 4:
        for x in range(stride):
            a = line[x - nch] if x >= nch else 0
            out[x] = (line[x] - _paeth(a, prev[x], prev[x - nch] if x >= nch else 0)) & 255
    else:
        raise ValueError('bad filter %d' % ft)
    return out


def filter_cost(fbytes):
    return sum(v if v < 128 else 256 - v for v in fbytes)


def best_two(line, prev, nch):
    """Indices of the two cheapest filter types for this scanline (ascending cost)."""
    costs = [(filter_cost(filter_row(line, prev, nch, ft)), ft) for ft in range(5)]
    costs.sort()
    return costs[0][1], costs[1][1]


def unfilter_row(fbytes, prev, nch, ft):
    stride = len(fbytes)
    line = bytearray(fbytes)
    if ft == 0:
        pass
    elif ft == 1:
        for x in range(nch, stride):
            line[x] = (line[x] + line[x - nch]) & 255
    elif ft == 2:
        for x in range(stride):
            line[x] = (line[x] + prev[x]) & 255
    elif ft == 3:
        for x in range(stride):
            a = line[x - nch] if x >= nch else 0
            line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
    elif ft == 4:
        for x in range(stride):
            a = line[x - nch] if x >= nch else 0
            line[x] = (line[x] + _paeth(a, prev[x], prev[x - nch] if x >= nch else 0)) & 255
    else:
        raise ValueError('bad filter %d' % ft)
    return line


def write_png_filters(path, w, h, nch, pixels, filters):
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[nch]
    stride = w * nch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pixels[y * stride:(y + 1) * stride]
        raw.append(filters[y])
        raw += filter_row(line, prev, nch, filters[y])
        prev = line
    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    out += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(out)


def read_png_filters(path):
    """Return (w, h, nch, pixels, filters) reading the stored filter type per row."""
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    i = 8
    idat = []
    ihdr = None
    while i < len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]
        t = d[i + 4:i + 8]
        data = d[i + 8:i + 8 + n]
        if t == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', data)
        elif t == b'IDAT':
            idat.append(data)
        elif t == b'IEND':
            break
        i += 12 + n
    w, h, bd, ct, comp, filt, inter = ihdr
    assert bd == 8 and inter == 0
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(b''.join(idat))
    stride = w * nch
    out = bytearray(h * stride)
    filters = []
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = unfilter_row(raw[pos:pos + stride], prev, nch, ft)
        pos += stride
        out[y * stride:(y + 1) * stride] = line
        filters.append(ft)
        prev = line
    return w, h, nch, out, filters
