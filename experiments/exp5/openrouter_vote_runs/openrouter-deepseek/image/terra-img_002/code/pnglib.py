import struct, zlib

def read_png(path):
    d = open(path, 'rb').read()
    assert d[:8] == b'\x89PNG\r\n\x1a\n', 'not a png'
    i = 8
    idat = bytearray()
    w = h = bd = ct = inter = None
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        data = d[i+8:i+8+ln]
        if typ == b'IHDR':
            w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', data)
        elif typ == b'IDAT':
            idat += data
        elif typ == b'IEND':
            break
        i += 12 + ln
    assert bd == 8 and inter == 0, 'unsupported png'
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    out = bytearray(h * stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos+stride]); pos += stride
        base = y * stride
        if ft == 0:
            pass
        elif ft == 1:
            for k in range(bpp, stride):
                line[k] = (line[k] + line[k-bpp]) & 255
        elif ft == 2:
            for k in range(stride):
                line[k] = (line[k] + out[base-stride+k]) & 255
        elif ft == 3:
            for k in range(stride):
                a = line[k-bpp] if k >= bpp else 0
                line[k] = (line[k] + ((a + out[base-stride+k]) >> 1)) & 255
        elif ft == 4:
            for k in range(stride):
                a = line[k-bpp] if k >= bpp else 0
                b = out[base-stride+k]
                c = out[base-stride+k-bpp] if k >= bpp else 0
                p = a + b - c
                pa = abs(p-a); pb = abs(p-b); pc = abs(p-c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[k] = (line[k] + pr) & 255
        else:
            raise ValueError('bad filter %d' % ft)
        out[base:base+stride] = line
    return w, h, bpp, out

def write_png(path, w, h, bpp, pix):
    ct = {1: 0, 3: 2, 4: 6}[bpp]
    stride = w * bpp
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pix[y*stride:(y+1)*stride]
    comp = zlib.compress(bytes(raw), 9)
    def chunk(t, data):
        return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    step = 65536
    for i in range(0, len(comp), step):
        out += chunk(b'IDAT', comp[i:i+step])
    out += chunk(b'IEND', b'')
    open(path, 'wb').write(bytes(out))
