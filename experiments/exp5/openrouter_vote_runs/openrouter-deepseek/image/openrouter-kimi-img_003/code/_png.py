import struct, zlib

def read_png(path):
    """Return (w, h, ch, pixels, filters)."""
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a png')
    i = 8
    idat = []
    ihdr = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        data = d[i+8:i+8+ln]
        if typ == b'IHDR':
            ihdr = data
        elif typ == b'IDAT':
            idat.append(data)
        elif typ == b'IEND':
            break
        i += 12 + ln
    w, h, depth, ctype, comp, filt, inter = struct.unpack('>IIBBBBB', ihdr)
    if depth != 8 or inter != 0 or ctype not in (0, 2, 4, 6):
        raise ValueError('unsupported png format')
    ch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(b''.join(idat))
    stride = w * ch
    out = bytearray(h * stride)
    filters = []
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        filters.append(ft)
        line = bytearray(raw[pos:pos+stride]); pos += stride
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
                b = prev[x]
                c = prev[x-ch] if x >= ch else 0
                p = a + b - c
                pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                line[x] = (line[x] + pr) & 255
        elif ft != 0:
            raise ValueError('bad filter')
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, ch, bytes(out), filters


def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def filter_row(line, prev, ch, ft):
    """Return filtered bytes for one row using filter type ft."""
    stride = len(line)
    out = bytearray(stride)
    if ft == 0:
        return bytes(line)
    if ft == 1:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - a) & 255
    elif ft == 2:
        for x in range(stride):
            out[x] = (line[x] - prev[x]) & 255
    elif ft == 3:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            out[x] = (line[x] - ((a + prev[x]) >> 1)) & 255
    elif ft == 4:
        for x in range(stride):
            a = line[x-ch] if x >= ch else 0
            b = prev[x]
            c = prev[x-ch] if x >= ch else 0
            out[x] = (line[x] - _paeth(a, b, c)) & 255
    else:
        raise ValueError('bad filter')
    return bytes(out)


def row_costs(pixels, w, h, ch):
    """Cost of each filter type for every row (deterministic heuristic)."""
    stride = w * ch
    costs = []
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        prev = pixels[(y-1)*stride:y*stride] if y else bytes(stride)
        row = []
        for ft in range(5):
            f = filter_row(line, prev, ch, ft)
            row.append(sum(v if v < 128 else 256 - v for v in f))
        costs.append(row)
    return costs


def write_png(path, w, h, ch, pixels, filters):
    ctype = {1: 0, 3: 2, 2: 4, 4: 6}[ch]
    stride = w * ch
    raw = bytearray()
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        prev = pixels[(y-1)*stride:y*stride] if y else bytes(stride)
        raw.append(filters[y])
        raw += filter_row(line, prev, ch, filters[y])

    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', w, h, 8, ctype, 0, 0, 0)
    comp = zlib.compress(bytes(raw), 9)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += chunk(b'IHDR', ihdr)
    step = 65536
    for i in range(0, len(comp), step):
        out += chunk(b'IDAT', comp[i:i+step])
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(bytes(out))
