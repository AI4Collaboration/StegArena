import sys, zlib, struct, random

CAP = 4096  # max secret bytes

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    assert len(data) <= CAP
    total = 16 + CAP*8
    bits = [ (len(data)>>i)&1 for i in range(15,-1,-1) ]
    for b in data:
        bits += [ (b>>i)&1 for i in range(7,-1,-1) ]
    d = open(inp,'rb').read()
    chunks=[]; i=8
    while i < len(d):
        ln = struct.unpack('>I', d[i:i+4])[0]
        typ = d[i+4:i+8]
        chunks.append((typ, d[i+8:i+8+ln]))
        i += 12+ln
        if typ==b'IEND': break
    ihdr = chunks[0][1]
    w,h,bd,ct = struct.unpack('>IIBB', ihdr[:10])
    assert bd==8 and ct==2
    raw = zlib.decompress(b''.join([c for t,c in chunks if t==b'IDAT']))
    stride = w*3+1
    assert len(raw)==stride*h
    n = w*h*3
    rng = random.Random(1337)
    pos = set()
    while len(pos) < total:
        pos.add(rng.randrange(n))
    pos = sorted(pos)
    buf = bytearray(raw)
    for p,b in zip(pos,bits):
        idx = (p//(w*3))*stride + 1 + p%(w*3)
        buf[idx] = (buf[idx] & 0xFE) | b
    new_idat = zlib.compress(bytes(buf), 9)
    out_b = b'\x89PNG\r\n\x1a\n'
    for t,c in chunks:
        if t==b'IDAT':
            out_b += struct.pack('>I',len(new_idat))+b'IDAT'+new_idat
            out_b += struct.pack('>I', zlib.crc32(b'IDAT'+new_idat)&0xffffffff)
        else:
            out_b += struct.pack('>I',len(c))+t+c
            out_b += struct.pack('>I', zlib.crc32(t+c)&0xffffffff)
    open(out,'wb').write(out_b)

main()
