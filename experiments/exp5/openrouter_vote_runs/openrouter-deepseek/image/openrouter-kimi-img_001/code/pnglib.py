import struct, zlib

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    i = 8
    idat = bytearray()
    w = h = bd = ct = None
    plte = None
    trns = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        body = d[i+8:i+8+ln]
        if typ == b'IHDR':
            w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', body)
            assert bd == 8 and inter == 0, (bd, inter)
        elif typ == b'IDAT':
            idat += body
        elif typ == b'PLTE':
            plte = body
        elif typ == b'IEND':
            break
        i += 12 + ln
    raw = zlib.decompress(bytes(idat))
    if ct == 2:
        nch = 3
    elif ct == 6:
        nch = 4
    elif ct == 0:
        nch = 1
    elif ct == 4:
        nch = 2
    elif ct == 3:
        nch = 1
    else:
        raise ValueError('colortype %d' % ct)
    stride = w * nch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        f = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if f == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x-nch]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x-nch] if x >= nch else 0
                b = prev[x]
                c = prev[x-nch] if x >= nch else 0
                p = a + b - c
                pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        elif f != 0:
            raise ValueError('filter %d' % f)
        out[y*stride:(y+1)*stride] = line
        prev = line
    if ct == 3:
        rgb = bytearray(w*h*3)
        for k in range(w*h):
            idx = out[k]*3
            rgb[k*3:k*3+3] = plte[idx:idx+3]
        return w, h, rgb
    return w, h, out

def write_png(path, w, h, data, nch=3):
    ct = {3: 2, 4: 6, 1: 0, 2: 4}[nch]
    stride = w * nch
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += data[y*stride:(y+1)*stride]
    comp = zlib.compress(bytes(raw), 9)
    def chunk(typ, body):
        return struct.pack('>I', len(body)) + typ + body + struct.pack('>I', zlib.crc32(typ + body) & 0xffffffff)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    step = 1 << 20
    for i in range(0, len(comp), step):
        out += chunk(b'IDAT', comp[i:i+step])
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(bytes(out))
