"""Minimal pure-stdlib PNG reader/writer (8-bit, non-interlaced)."""
import struct, zlib


def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    data = open(path, 'rb').read()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a png')
    i = 8
    idat = []
    w = h = bd = ct = il = None
    plte = None
    trns = None
    while i < len(data):
        ln = struct.unpack('>I', data[i:i + 4])[0]
        typ = data[i + 4:i + 8]
        body = data[i + 8:i + 8 + ln]
        i += 12 + ln
        if typ == b'IHDR':
            w, h, bd, ct, cm, fm, il = struct.unpack('>IIBBBBB', body)
        elif typ == b'IDAT':
            idat.append(body)
        elif typ == b'PLTE':
            plte = body
        elif typ == b'IEND':
            break
    if bd != 8 or il != 0:
        raise ValueError('unsupported png (bitdepth=%s interlace=%s)' % (bd, il))
    nch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(b''.join(idat))
    stride = w * nch
    out = bytearray(stride * h)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        ft = raw[pos]; pos += 1
        line = bytearray(raw[pos:pos + stride]); pos += stride
        if ft == 0:
            pass
        elif ft == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x - nch]) & 0xFF
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ft == 3:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                c = prev[x - nch] if x >= nch else 0
                line[x] = (line[x] + _paeth(a, prev[x], c)) & 0xFF
        else:
            raise ValueError('bad filter %d' % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line
    # normalise to RGB
    if ct == 2:
        rgb = out
    elif ct == 6:
        rgb = bytearray(w * h * 3)
        for p in range(w * h):
            rgb[3 * p:3 * p + 3] = out[4 * p:4 * p + 3]
    elif ct == 0:
        rgb = bytearray(w * h * 3)
        for p in range(w * h):
            v = out[p]
            rgb[3 * p] = rgb[3 * p + 1] = rgb[3 * p + 2] = v
    elif ct == 3:
        rgb = bytearray(w * h * 3)
        for p in range(w * h):
            k = out[p] * 3
            rgb[3 * p:3 * p + 3] = plte[k:k + 3]
    elif ct == 4:
        rgb = bytearray(w * h * 3)
        for p in range(w * h):
            v = out[2 * p]
            rgb[3 * p] = rgb[3 * p + 1] = rgb[3 * p + 2] = v
    else:
        raise ValueError('bad colour type')
    return w, h, rgb


def _chunk(typ, body):
    return (struct.pack('>I', len(body)) + typ + body +
            struct.pack('>I', zlib.crc32(typ + body) & 0xFFFFFFFF))


def write_png(path, w, h, rgb):
    stride = w * 3
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = rgb[y * stride:(y + 1) * stride]
        # filter 2 (Up) is cheap and compresses well for smooth images
        f = bytearray(stride)
        for x in range(stride):
            f[x] = (line[x] - prev[x]) & 0xFF
        raw.append(2)
        raw += f
        prev = line
    comp = zlib.compress(bytes(raw), 9)
    out = [b'\x89PNG\r\n\x1a\n',
           _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))]
    step = 1 << 20
    for k in range(0, len(comp), step):
        out.append(_chunk(b'IDAT', comp[k:k + step]))
    out.append(_chunk(b'IEND', b''))
    open(path, 'wb').write(b''.join(out))
