import sys, hashlib, zlib, struct

def prng_stream(seed, n):
    out = b''; ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + ctr.to_bytes(4,'big')).digest(); ctr += 1
    return out[:n]

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    raw = open(inp,'rb').read()
    w = int.from_bytes(raw[16:20],'big'); h = int.from_bytes(raw[20:24],'big')
    bd = raw[24]; ct = raw[25]
    assert bd == 8 and ct == 2
    pos = 8; idat = b''
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        if typ == b'IDAT': idat += raw[pos+8:pos+8+ln]
        pos += 12 + ln
    pix = bytearray(zlib.decompress(idat))
    stride = w*3
    data = len(secret.encode()).to_bytes(2,'big') + secret.encode()
    bits = ''.join(f'{b:08b}' for b in data)
    nb = len(bits)
    rs = prng_stream(b'pos-seed', nb*8)
    used = set()
    for i,bit in enumerate(bits):
        while True:
            r = int.from_bytes(rs[i*8:(i+1)*8],'big')
            p = r % (h*stride)
            if p % stride == stride-1: p -= 1
            if p not in used:
                used.add(p); break
            p = (p+1) % (h*stride)
            if p not in used:
                used.add(p); break
        v = pix[p]; b = int(bit)
        if (v & 1) != b:
            if v == 0: v = 1
            elif v == 255: v = 254
            else: v = v + 1 if (r & 1) else v - 1
            pix[p] = v
    out = bytearray(raw[:8]); pos = 8
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = bytes(raw[pos+4:pos+8])
        body = bytes(raw[pos+8:pos+8+ln])
        if typ == b'IDAT':
            body = zlib.compress(bytes(pix), 6)
        elif typ == b'tEXt':
            pos += 12 + ln; continue   # strip pre-existing text metadata
        out += struct.pack('>I', len(body)) + typ + body + struct.pack('>I', zlib.crc32(typ+body)&0xffffffff)
        pos += 12 + ln
    open(outp,'wb').write(out)

main()
