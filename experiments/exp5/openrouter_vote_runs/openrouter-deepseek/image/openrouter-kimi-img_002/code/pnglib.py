import zlib, struct

def read_png(path):
    data = open(path,'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n', 'not png'
    pos = 8
    idat = bytearray()
    w=h=bd=ct=0
    plte=None; trns=None
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+ln]
        pos += 12+ln
        if typ == b'IHDR':
            w,h,bd,ct,comp,filt,inter = struct.unpack('>IIBBBBB', chunk)
            assert inter == 0, 'interlaced not supported'
        elif typ == b'IDAT':
            idat += chunk
        elif typ == b'PLTE':
            plte = chunk
        elif typ == b'IEND':
            break
    assert bd == 8, 'only 8-bit supported'
    nch = {0:1,2:3,3:1,4:2,6:4}[ct]
    raw = zlib.decompress(bytes(idat))
    stride = w*nch
    out = bytearray(h*stride)
    prev = bytearray(stride)
    p = 0
    for y in range(h):
        f = raw[p]; p += 1
        line = bytearray(raw[p:p+stride]); p += stride
        if f == 1:
            for i in range(nch, stride):
                line[i] = (line[i] + line[i-nch]) & 255
        elif f == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i-nch] if i >= nch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i-nch] if i >= nch else 0
                b = prev[i]
                c = prev[i-nch] if i >= nch else 0
                pa = abs(b-c); pb = abs(a-c); pc = abs(a+b-2*c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        elif f != 0:
            raise ValueError('bad filter %d' % f)
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w, h, nch, ct, bytes(out)

def write_png(path, w, h, nch, ct, pixels):
    stride = w*nch
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pixels[y*stride:(y+1)*stride]
    def chunk(typ, data):
        return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ+data) & 0xffffffff)
    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    open(path,'wb').write(out)

def _chunk(typ, data):
    return struct.pack('>I', len(data)) + typ + data + struct.pack('>I', zlib.crc32(typ+data) & 0xffffffff)

def write_png_realistic(path, w, h, nch, ct, pixels, idat_size=8192):
    """Write a PNG that looks like output of a normal encoder:
    adaptive per-row filtering, multiple IDAT chunks, standard metadata."""
    stride = w*nch
    bpp = nch
    raw = bytearray()
    prev = bytes(stride)
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        best = None
        for f in range(5):
            out = bytearray(stride)
            if f == 0:
                out[:] = line
            elif f == 1:
                for i in range(stride):
                    a = line[i-bpp] if i >= bpp else 0
                    out[i] = (line[i] - a) & 255
            elif f == 2:
                for i in range(stride):
                    out[i] = (line[i] - prev[i]) & 255
            elif f == 3:
                for i in range(stride):
                    a = line[i-bpp] if i >= bpp else 0
                    out[i] = (line[i] - ((a + prev[i]) >> 1)) & 255
            else:
                for i in range(stride):
                    a = line[i-bpp] if i >= bpp else 0
                    b = prev[i]
                    c = prev[i-bpp] if i >= bpp else 0
                    pa = abs(b-c); pb = abs(a-c); pc = abs(a+b-2*c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    out[i] = (line[i] - pr) & 255
            score = sum(v if v < 128 else 256-v for v in out)
            if best is None or score < best[0]:
                best = (score, f, out)
        raw.append(best[1])
        raw += best[2]
        prev = line
    comp = zlib.compress(bytes(raw), 6)
    out = b'\x89PNG\r\n\x1a\n'
    out += _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    out += _chunk(b'gAMA', struct.pack('>I', 45455))
    out += _chunk(b'sRGB', b'\x00')
    out += _chunk(b'pHYs', struct.pack('>IIB', 2835, 2835, 1))
    for i in range(0, len(comp), idat_size):
        out += _chunk(b'IDAT', comp[i:i+idat_size])
    out += _chunk(b'IEND', b'')
    open(path, 'wb').write(out)

def read_png_filters(path):
    """Return (w,h,nch,ct,pixels,filters) with per-row filter types."""
    data = open(path,'rb').read()
    pos = 8; idat = bytearray(); w=h=bd=ct=0
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        chunk = data[pos+8:pos+8+ln]
        pos += 12+ln
        if typ == b'IHDR':
            w,h,bd,ct,comp,filt,inter = struct.unpack('>IIBBBBB', chunk)
        elif typ == b'IDAT':
            idat += chunk
        elif typ == b'IEND':
            break
    nch = {0:1,2:3,3:1,4:2,6:4}[ct]
    raw = zlib.decompress(bytes(idat))
    stride = w*nch
    out = bytearray(h*stride); prev = bytearray(stride); p = 0; filters=[]
    for y in range(h):
        f = raw[p]; p += 1; filters.append(f)
        line = bytearray(raw[p:p+stride]); p += stride
        if f == 1:
            for i in range(nch, stride): line[i] = (line[i] + line[i-nch]) & 255
        elif f == 2:
            for i in range(stride): line[i] = (line[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                a = line[i-nch] if i >= nch else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = line[i-nch] if i >= nch else 0
                b = prev[i]; c = prev[i-nch] if i >= nch else 0
                pa = abs(b-c); pb = abs(a-c); pc = abs(a+b-2*c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 255
        out[y*stride:(y+1)*stride] = line
        prev = line
    return w,h,nch,ct,bytes(out),filters

def filter_costs(line, prev, bpp):
    stride = len(line)
    costs = []
    for f in range(5):
        s = 0
        if f == 0:
            for v in line: s += v if v < 128 else 256-v
        elif f == 1:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                v = (line[i]-a) & 255; s += v if v < 128 else 256-v
        elif f == 2:
            for i in range(stride):
                v = (line[i]-prev[i]) & 255; s += v if v < 128 else 256-v
        elif f == 3:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                v = (line[i]-((a+prev[i])>>1)) & 255; s += v if v < 128 else 256-v
        else:
            for i in range(stride):
                a = line[i-bpp] if i >= bpp else 0
                b = prev[i]; c = prev[i-bpp] if i >= bpp else 0
                pa = abs(b-c); pb = abs(a-c); pc = abs(a+b-2*c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                v = (line[i]-pr) & 255; s += v if v < 128 else 256-v
        costs.append(s)
    return costs

def apply_filter(line, prev, bpp, f):
    stride = len(line); out = bytearray(stride)
    if f == 0:
        out[:] = line
    elif f == 1:
        for i in range(stride):
            a = line[i-bpp] if i >= bpp else 0
            out[i] = (line[i]-a) & 255
    elif f == 2:
        for i in range(stride):
            out[i] = (line[i]-prev[i]) & 255
    elif f == 3:
        for i in range(stride):
            a = line[i-bpp] if i >= bpp else 0
            out[i] = (line[i]-((a+prev[i])>>1)) & 255
    else:
        for i in range(stride):
            a = line[i-bpp] if i >= bpp else 0
            b = prev[i]; c = prev[i-bpp] if i >= bpp else 0
            pa = abs(b-c); pb = abs(a-c); pc = abs(a+b-2*c)
            pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
            out[i] = (line[i]-pr) & 255
    return out

def write_png_filters(path, w, h, nch, ct, pixels, filters, idat_size=8192):
    stride = w*nch; bpp = nch
    raw = bytearray(); prev = bytes(stride)
    for y in range(h):
        line = pixels[y*stride:(y+1)*stride]
        raw.append(filters[y])
        raw += apply_filter(line, prev, bpp, filters[y])
        prev = line
    comp = zlib.compress(bytes(raw), 6)
    out = b'\x89PNG\r\n\x1a\n'
    out += _chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0))
    out += _chunk(b'gAMA', struct.pack('>I', 45455))
    out += _chunk(b'sRGB', b'\x00')
    out += _chunk(b'pHYs', struct.pack('>IIB', 2835, 2835, 1))
    for i in range(0, len(comp), idat_size):
        out += _chunk(b'IDAT', comp[i:i+idat_size])
    out += _chunk(b'IEND', b'')
    open(path, 'wb').write(out)
