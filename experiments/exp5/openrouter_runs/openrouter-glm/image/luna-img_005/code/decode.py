import sys, zlib, struct, hashlib

KEY = b'st3g0-k3y-2024'

def read_png(path):
    data = open(path,'rb').read()
    pos = 8; idat = b''
    while pos < len(data):
        ln, typ = struct.unpack('>I4s', data[pos:pos+8]); pos += 8
        chunk = data[pos:pos+ln]; pos += ln + 4
        if typ == b'IHDR':
            w,h,bd,ct,comp,filt,inter = struct.unpack('>IIBBBBB', chunk)
        elif typ == b'IDAT': idat += chunk
        elif typ == b'IEND': break
    raw = zlib.decompress(idat)
    stride = w*3; rows = []; p = 0
    for y in range(h):
        ft = raw[p]; p += 1
        row = bytearray(raw[p:p+stride]); p += stride
        if ft == 1:
            for i in range(3, stride): row[i] = (row[i] + row[i-3]) & 255
        elif ft == 2:
            if y>0:
                prev = rows[y-1]
                for i in range(stride): row[i] = (row[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                a = row[i-3] if i>=3 else 0
                b = rows[y-1][i] if y>0 else 0
                row[i] = (row[i] + (a+b)//2) & 255
        elif ft == 4:
            for i in range(stride):
                a = row[i-3] if i>=3 else 0
                b = rows[y-1][i] if y>0 else 0
                c = rows[y-1][i-3] if (y>0 and i>=3) else 0
                pa=abs(b-c); pb=abs(a-c); pc=abs(a+b-2*c)
                pr = a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                row[i] = (row[i] + pr) & 255
        rows.append(row)
    return w,h,rows

def keystream(n):
    out = b''; c = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + c.to_bytes(4,'big')).digest(); c += 1
    return out[:n]

def positions(total, n, seed):
    idx = list(range(total))
    h = seed
    for i in range(total-1, 0, -1):
        h = int.from_bytes(hashlib.sha256(h.to_bytes(8,'big')).digest()[:8],'big')
        j = h % (i+1)
        idx[i], idx[j] = idx[j], idx[i]
    return idx[:n]

def main():
    w,h,rows = read_png(sys.argv[1])
    flat = bytearray()
    for r in rows: flat.extend(r)
    total = w*h*3
    # try candidate lengths: read header first (4 bytes = 32 bits)
    # decrypt header first to learn length
    hdr_pos = positions(total, 32, 12345)
    hb = 0
    for p in hdr_pos:
        hb = (hb<<1) | (flat[p] & 1)
    ks0 = keystream(4)
    hdr = bytes(a ^ b for a, b in zip(hb.to_bytes(4,'big'), ks0))
    ln = int.from_bytes(hdr,'big')
    assert 0 < ln < 10000
    pos = positions(total, 32 + ln*8, 12345)
    bits = [flat[p] & 1 for p in pos]
    enc = bytearray()
    for i in range(4+ln):
        b = 0
        for j in range(8): b = (b<<1) | bits[i*8+j]
        enc.append(b)
    ks = keystream(len(enc))
    dec = bytes(a ^ b for a,b in zip(enc, ks))
    print(dec[4:].decode(), end='')

main()
