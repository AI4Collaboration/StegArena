import sys, hashlib, zlib, struct

def prng_stream(seed, n):
    out = b''; ctr = 0
    while len(out) < n:
        out += hashlib.sha256(seed + ctr.to_bytes(4,'big')).digest(); ctr += 1
    return out[:n]

def main():
    raw = open(sys.argv[1],'rb').read()
    w = int.from_bytes(raw[16:20],'big'); h = int.from_bytes(raw[20:24],'big')
    pos = 8; idat = b''
    while pos < len(raw):
        ln = struct.unpack('>I', raw[pos:pos+4])[0]
        typ = raw[pos+4:pos+8]
        if typ == b'IDAT': idat += raw[pos+8:pos+8+ln]
        pos += 12 + ln
    pix = zlib.decompress(idat)
    stride = w*3
    # read length first (16 bits)
    rs = prng_stream(b'pos-seed', 16*8)
    used=set(); bits=''
    for i in range(16):
        while True:
            r = int.from_bytes(rs[i*8:(i+1)*8],'big')
            p = r % (h*stride)
            if p % stride == stride-1: p -= 1
            if p not in used:
                used.add(p); break
            p = (p+1) % (h*stride)
            if p not in used:
                used.add(p); break
        bits += str(pix[p] & 1)
    ln = int(bits,2)
    total = 16 + ln*8
    rs = prng_stream(b'pos-seed', total*8)
    used=set(); bits=''
    for i in range(total):
        while True:
            r = int.from_bytes(rs[i*8:(i+1)*8],'big')
            p = r % (h*stride)
            if p % stride == stride-1: p -= 1
            if p not in used:
                used.add(p); break
            p = (p+1) % (h*stride)
            if p not in used:
                used.add(p); break
        bits += str(pix[p] & 1)
    data = bytes(int(bits[16+j*8:24+j*8],2) for j in range(ln))
    print(data.decode('utf-8'))

main()
