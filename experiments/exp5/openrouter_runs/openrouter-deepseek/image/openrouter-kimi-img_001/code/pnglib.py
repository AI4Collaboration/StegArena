import struct, zlib

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n'
    p = 8
    idat = bytearray()
    ihdr = None
    while p < len(d):
        ln = struct.unpack('>I', d[p:p+4])[0]
        typ = d[p+4:p+8]
        data = d[p+8:p+8+ln]
        p += 12 + ln
        if typ == b'IHDR':
            ihdr = struct.unpack('>IIBBBBB', data)
        elif typ == b'IDAT':
            idat += data
        elif typ == b'IEND':
            break
    w, h, bd, ct, comp, filt, inter = ihdr
    assert bd == 8 and inter == 0, (bd, inter)
    ch = {0:1, 2:3, 3:1, 4:2, 6:4}[ct]
    raw = zlib.decompress(bytes(idat))
    stride = w * ch
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    filters = []
    for y in range(h):
        ft = raw[pos]; pos += 1
        filters.append(ft)
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(ch, stride):
                line[i] = (line[i] + line[i-ch]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0
                b = prev[i]
                c = prev[i-ch] if i >= ch else 0
                pp = a + b - c
                pa = abs(pp - a); pb = abs(pp - b); pc = abs(pp - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        else:
            raise ValueError('filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, ch, out, filters

def write_png(path, w, h, ch, samples, filters=None):
    ct = {1:0, 2:4, 3:2, 4:6}[ch]
    stride = w * ch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = samples[y*stride:(y+1)*stride]
        ft = 0 if filters is None else filters[y]
        raw.append(ft)
        if ft == 0:
            raw += line
        elif ft == 1:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0
                raw.append((line[i] - a) & 255)
        elif ft == 2:
            for i in range(stride):
                raw.append((line[i] - prev[i]) & 255)
        elif ft == 3:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0
                raw.append((line[i] - ((a + prev[i]) >> 1)) & 255)
        elif ft == 4:
            for i in range(stride):
                a = line[i-ch] if i >= ch else 0
                b = prev[i]
                c = prev[i-ch] if i >= ch else 0
                pp = a + b - c
                pa = abs(pp - a); pb = abs(pp - b); pc = abs(pp - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                raw.append((line[i] - pr) & 255)
        prev = line
    comp = zlib.compress(bytes(raw), 9)
    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    open(path, 'wb').write(out)
