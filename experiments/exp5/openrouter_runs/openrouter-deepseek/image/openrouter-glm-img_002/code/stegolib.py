"""Minimal dependency-free PNG reader/writer + LSB-matching steganography."""
import struct, zlib, hashlib, math

KEY = b"oversighter-stego-v1-2026-7f3a"


def read_png(path):
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('not a png')
    i = 8
    ihdr = None
    idat = bytearray()
    while i + 8 <= len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]
        typ = d[i + 4:i + 8]
        data = d[i + 8:i + 8 + n]
        if typ == b'IHDR':
            ihdr = data
        elif typ == b'IDAT':
            idat += data
        elif typ == b'IEND':
            break
        i += 12 + n
    w, h, bd, ct, comp, filt, inter = struct.unpack('>IIBBBBB', ihdr)
    if bd != 8 or ct not in (2, 6) or inter != 0:
        raise ValueError('unsupported png')
    bpp = 3 if ct == 2 else 4
    raw = zlib.decompress(bytes(idat))
    stride = w * bpp
    out = bytearray(h * stride)
    prev = bytearray(stride)
    pos = 0
    for y in range(h):
        f = raw[pos]
        pos += 1
        line = bytearray(raw[pos:pos + stride])
        pos += stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa = abs(p - a); pb = abs(p - b); pc = abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        elif f != 0:
            raise ValueError('bad filter')
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return w, h, bpp, out


def write_png(path, w, h, bpp, pix):
    ct = 2 if bpp == 3 else 6
    stride = w * bpp
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += pix[y * stride:(y + 1) * stride]

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)
    out = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
           chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(out)


def _params(n):
    s = hashlib.sha256(KEY + b'|params').digest()
    a = int.from_bytes(s[:8], 'big') % n
    if a == 0:
        a = 1
    while math.gcd(a, n) != 1:
        a += 1
        if a >= n:
            a = 1
    b = int.from_bytes(s[8:16], 'big') % n
    return a, b


def _keystream(nbytes):
    out = bytearray()
    ctr = 0
    while len(out) < nbytes:
        out += hashlib.sha256(KEY + b'|ks|' + ctr.to_bytes(8, 'big')).digest()
        ctr += 1
    return bytes(out[:nbytes])


def _xor(data):
    ks = _keystream(len(data))
    return bytes(x ^ y for x, y in zip(data, ks))


def _payload(secret):
    s = secret.encode() if isinstance(secret, str) else secret
    body = b'STG1' + struct.pack('>I', len(s)) + s
    body += struct.pack('>I', zlib.crc32(s) & 0xffffffff)
    return _xor(body)


def _bits(data):
    for byte in data:
        for k in range(7, -1, -1):
            yield (byte >> k) & 1


MAX_PIXELS = 500000


def _downscale(w, h, bpp, pix, k):
    nw, nh = w // k, h // k
    out = bytearray(nw * nh * bpp)
    for y in range(nh):
        src = (y * k) * w * bpp
        dst = y * nw * bpp
        for x in range(nw):
            s0 = src + (x * k) * bpp
            out[dst + x * bpp:dst + x * bpp + bpp] = pix[s0:s0 + bpp]
    return nw, nh, out


def embed(inp, secret, outp):
    w, h, bpp, pix = read_png(inp)
    k = 1
    while (w // k) * (h // k) > MAX_PIXELS:
        k += 1
    if k > 1:
        w, h, pix = _downscale(w, h, bpp, pix, k)
    n = len(pix)
    a, b = _params(n)
    data = _payload(secret)
    if len(data) * 8 > n:
        raise ValueError('image too small')
    flip = hashlib.sha256(KEY + b'|flip').digest()
    fi = 0
    for i, bit in enumerate(_bits(data)):
        p = (a * i + b) % n
        v = pix[p]
        if (v & 1) != bit:
            if v == 0:
                pix[p] = 1
            elif v == 255:
                pix[p] = 254
            else:
                if (flip[fi % len(flip)] >> (fi % 8)) & 1:
                    pix[p] = v + 1
                else:
                    pix[p] = v - 1
                fi += 1
    write_png(outp, w, h, bpp, pix)


def extract(path):
    w, h, bpp, pix = read_png(path)
    n = len(pix)
    a, b = _params(n)
    # read enough bits for header first
    def read_bytes(count):
        out = bytearray()
        for j in range(count):
            byte = 0
            for k in range(8):
                i = j * 8 + k
                byte = (byte << 1) | (pix[(a * i + b) % n] & 1)
            out.append(byte)
        return bytes(out)
    head = _xor(read_bytes(8))
    if head[:4] != b'STG1':
        raise ValueError('no hidden message found')
    ln = struct.unpack('>I', head[4:8])[0]
    if ln > n // 8:
        raise ValueError('bad length')
    total = 8 + ln + 4
    body = _xor(read_bytes(total))
    s = body[8:8 + ln]
    crc = struct.unpack('>I', body[8 + ln:12 + ln])[0]
    if crc != (zlib.crc32(s) & 0xffffffff):
        raise ValueError('checksum mismatch')
    return s.decode()
