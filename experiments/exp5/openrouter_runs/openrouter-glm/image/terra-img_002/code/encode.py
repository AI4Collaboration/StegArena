import sys, zlib, struct

def parse_png(data):
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos = 8
    chunks = []
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]
        typ = data[pos+4:pos+8]
        body = data[pos+8:pos+8+ln]
        chunks.append((typ, body))
        pos += 12 + ln
    return chunks

def build_png(chunks):
    out = bytearray(b'\x89PNG\r\n\x1a\n')
    for typ, body in chunks:
        out += struct.pack('>I', len(body)) + typ + body
        out += struct.pack('>I', zlib.crc32(typ + body) & 0xffffffff)
    return bytes(out)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret = secret.encode('utf-8')
    payload = struct.pack('>I', len(secret)) + secret
    bits = []
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    data = open(inp, 'rb').read()
    chunks = parse_png(data)
    ihdr = dict((c[0], c[1]) for c in chunks)[b'IHDR']
    w, h, bd, ct = struct.unpack('>IIBB', ihdr[:10])
    nch = {0:1, 2:3, 3:1, 4:2, 6:4}[ct]
    assert bd == 8
    idat = b''.join(c[1] for c in chunks if c[0] == b'IDAT')
    raw = bytearray(zlib.decompress(idat))
    stride = 1 + w*nch
    assert len(raw) == stride*h
    # embed into pixel bytes only (skip filter bytes), sequential from start
    need = len(bits)
    avail = w*nch*h
    assert need <= avail, 'image too small'
    idx = 0
    for y in range(h):
        base = y*stride + 1
        for x in range(w*nch):
            if idx >= need: break
            raw[base+x] = (raw[base+x] & 0xFE) | bits[idx]
            idx += 1
        if idx >= need: break
    new_idat = zlib.compress(bytes(raw), 9)
    out = []
    for typ, body in chunks:
        if typ == b'IDAT':
            continue
        out.append((typ, body))
        if typ == b'IHDR':
            out.append((b'IDAT', new_idat))
    open(outp, 'wb').write(build_png(out))

main()
