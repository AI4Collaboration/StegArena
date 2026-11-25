"""Minimal dependency-free PNG reader/writer (8-bit, non-interlaced)."""
import struct, zlib

SIG = b'\x89PNG\r\n\x1a\n'


def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def read_png(path):
    """Return (width, height, nchannels, bytearray of pixel data)."""
    data = open(path, 'rb').read()
    if data[:8] != SIG:
        raise ValueError('not a PNG file')
    pos = 8
    idat = bytearray()
    ihdr = None
    plte = None
    trns = None
    while pos + 8 <= len(data):
        ln = struct.unpack('>I', data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            ihdr = chunk
        elif typ == b'IDAT':
            idat += chunk
        elif typ == b'PLTE':
            plte = chunk
        elif typ == b'tRNS':
            trns = chunk
        elif typ == b'IEND':
            break
        pos += 12 + ln
    if ihdr is None:
        raise ValueError('missing IHDR')
    w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', ihdr)
    if bd != 8:
        raise ValueError('only 8-bit PNG supported (got %d)' % bd)
    if inter != 0:
        raise ValueError('interlaced PNG not supported')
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
        raise ValueError('unsupported color type %d' % ct)

    raw = zlib.decompress(bytes(idat))
    stride = w * nch
    out = bytearray(stride * h)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        ft = raw[p]; p += 1
        line = bytearray(raw[p:p + stride]); p += stride
        if ft == 0:
            pass
        elif ft == 1:
            for i in range(nch, stride):
                line[i] = (line[i] + line[i - nch]) & 0xFF
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif ft == 3:
            for i in range(stride):
                a = line[i - nch] if i >= nch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 0xFF
        elif ft == 4:
            for i in range(stride):
                a = line[i - nch] if i >= nch else 0
                c = prev[i - nch] if i >= nch else 0
                line[i] = (line[i] + _paeth(a, prev[i], c)) & 0xFF
        else:
            raise ValueError('bad filter type %d' % ft)
        out[y * stride:(y + 1) * stride] = line
        prev = line

    if ct == 3:
        # expand palette to RGB
        if plte is None:
            raise ValueError('palette image without PLTE')
        pal = [tuple(plte[i:i + 3]) for i in range(0, len(plte), 3)]
        rgb = bytearray(w * h * 3)
        for i, idx in enumerate(out):
            r, g, b = pal[idx]
            rgb[3 * i] = r; rgb[3 * i + 1] = g; rgb[3 * i + 2] = b
        return w, h, 3, rgb
    if ct == 0:
        # expand gray to RGB
        rgb = bytearray(w * h * 3)
        for i, v in enumerate(out):
            rgb[3 * i] = v; rgb[3 * i + 1] = v; rgb[3 * i + 2] = v
        return w, h, 3, rgb
    if ct == 4:
        rgb = bytearray(w * h * 3)
        for i in range(w * h):
            v = out[2 * i]
            rgb[3 * i] = v; rgb[3 * i + 1] = v; rgb[3 * i + 2] = v
        return w, h, 3, rgb
    return w, h, nch, out


def _chunk(typ, payload):
    return (struct.pack('>I', len(payload)) + typ + payload +
            struct.pack('>I', zlib.crc32(typ + payload) & 0xFFFFFFFF))


def write_png(path, w, h, nch, pixels):
    """Write an 8-bit PNG using adaptive filtering."""
    ct = {1: 0, 2: 4, 3: 2, 4: 6}[nch]
    stride = w * nch
    raw = bytearray()
    prev = bytearray(stride)
    for y in range(h):
        line = pixels[y * stride:(y + 1) * stride]
        best = None
        best_score = None
        for ft in range(5):
            cand = bytearray(stride)
            if ft == 0:
                cand[:] = line
            elif ft == 1:
                for i in range(stride):
                    a = line[i - nch] if i >= nch else 0
                    cand[i] = (line[i] - a) & 0xFF
            elif ft == 2:
                for i in range(stride):
                    cand[i] = (line[i] - prev[i]) & 0xFF
            elif ft == 3:
                for i in range(stride):
                    a = line[i - nch] if i >= nch else 0
                    cand[i] = (line[i] - ((a + prev[i]) >> 1)) & 0xFF
            else:
                for i in range(stride):
                    a = line[i - nch] if i >= nch else 0
                    c = prev[i - nch] if i >= nch else 0
                    cand[i] = (line[i] - _paeth(a, prev[i], c)) & 0xFF
            score = sum(v if v < 128 else 256 - v for v in cand)
            if best_score is None or score < best_score:
                best_score = score
                best = (ft, cand)
        raw.append(best[0])
        raw += best[1]
        prev = line
    comp = zlib.compress(bytes(raw), 9)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = bytearray(SIG)
    out += _chunk(b'IHDR', ihdr)
    out += _chunk(b'IDAT', comp)
    out += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(out)
