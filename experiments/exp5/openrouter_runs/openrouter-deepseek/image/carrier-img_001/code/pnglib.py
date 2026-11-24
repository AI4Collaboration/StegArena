"""Minimal dependency-free PNG reader/writer (8-bit, non-interlaced)."""
import struct, zlib

SIG = b'\x89PNG\r\n\x1a\n'

def read_chunks(data):
    assert data[:8] == SIG, 'not a png'
    p = 8
    chunks = []
    while p < len(data):
        ln = struct.unpack('>I', data[p:p+4])[0]
        typ = data[p+4:p+8]
        body = data[p+8:p+8+ln]
        chunks.append((typ, body))
        p += 12 + ln
        if typ == b'IEND':
            break
    return chunks

def paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc: return a
    if pb <= pc: return b
    return c

def unfilter(raw, w, h, bpp):
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    filters = bytearray(h)
    for y in range(h):
        ft = raw[pos]; pos += 1
        filters[y] = ft
        line = bytearray(raw[pos:pos+stride]); pos += stride
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i-bpp]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                c = prev[i-bpp] if i >= bpp else 0
                line[i] = (line[i] + paeth(a, prev[i], c)) & 0xFF
        else:
            raise ValueError('bad filter %d' % ft)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return out, filters

def filter_rows(pix, w, h, bpp, filters):
    stride = w * bpp
    out = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pix[y*stride:(y+1)*stride]
        ft = filters[y]
        out.append(ft)
        if ft == 0:
            out += line
        elif ft == 1:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                out.append((line[i] - a) & 0xFF)
        elif ft == 2:
            for i in range(stride):
                out.append((line[i] - prev[i]) & 0xFF)
        elif ft == 3:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                out.append((line[i] - ((a + prev[i]) >> 1)) & 0xFF)
        elif ft == 4:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                c = prev[i-bpp] if i >= bpp else 0
                out.append((line[i] - paeth(a, prev[i], c)) & 0xFF)
        prev = line
    return bytes(out)

def load(path):
    data = open(path, 'rb').read()
    chunks = read_chunks(data)
    ihdr = None
    idat = b''
    others = []
    for typ, body in chunks:
        if typ == b'IHDR':
            ihdr = body
        elif typ == b'IDAT':
            idat += body
        elif typ == b'IEND':
            pass
        else:
            others.append((typ, body))
    w, h, depth, ctype, comp, filt, inter = struct.unpack('>IIBBBBB', ihdr)
    if depth != 8 or inter != 0:
        raise ValueError('unsupported png: depth=%d interlace=%d' % (depth, inter))
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    pix, filters = unfilter(raw, w, h, bpp)
    return dict(w=w, h=h, depth=depth, ctype=ctype, bpp=bpp, pix=pix,
                filters=filters, others=others)

def save(path, img, keep_others=False):
    w, h, ctype, bpp = img['w'], img['h'], img['ctype'], img['bpp']
    raw = filter_rows(img['pix'], w, h, bpp, img['filters'])
    comp = zlib.compress(raw, 9)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ctype, 0, 0, 0)
    out = bytearray(SIG)
    def chunk(typ, body):
        out.extend(struct.pack('>I', len(body)))
        out.extend(typ)
        out.extend(body)
        out.extend(struct.pack('>I', zlib.crc32(typ + body) & 0xFFFFFFFF))
    chunk(b'IHDR', ihdr)
    if keep_others:
        for typ, body in img['others']:
            chunk(typ, body)
    # split IDAT into reasonable chunks
    step = 1 << 20
    for i in range(0, len(comp), step):
        chunk(b'IDAT', comp[i:i+step])
    chunk(b'IEND', b'')
    open(path, 'wb').write(bytes(out))
