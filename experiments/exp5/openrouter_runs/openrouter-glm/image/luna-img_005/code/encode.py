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
            assert bd==8 and ct==2 and inter==0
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

def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + bytes(r) for r in rows)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d)&0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB', w,h,8,2,0,0,0))
    out += chunk(b'IDAT', zlib.compress(raw, 9))
    out += chunk(b'IEND', b'')
    open(path,'wb').write(out)

def keystream(n):
    out = b''
    c = 0
    while len(out) < n:
        out += hashlib.sha256(KEY + c.to_bytes(4,'big')).digest(); c += 1
    return out[:n]

def positions(total, n, seed):
    # deterministic pseudo-random distinct indices via hashing sort
    idx = list(range(total))
    # Fisher-Yates with hash-based PRNG
    h = seed
    for i in range(total-1, 0, -1):
        h = int.from_bytes(hashlib.sha256(h.to_bytes(8,'big')).digest()[:8],'big')
        j = h % (i+1)
        idx[i], idx[j] = idx[j], idx[i]
    return idx[:n]

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    w,h,rows = read_png(inp)
    payload = len(secret).to_bytes(4,'big') + secret
    ks = keystream(len(payload))
    enc = bytes(a ^ b for a,b in zip(payload, ks))
    bits = []
    for b in enc:
        for i in range(8): bits.append((b >> (7-i)) & 1)
    total = w*h*3
    pos = positions(total, len(bits), 12345)
    flat = bytearray()
    for r in rows: flat.extend(r)
    for k, pidx in enumerate(pos):
        flat[pidx] = (flat[pidx] & 0xFE) | bits[k]
    rows = [flat[y*w*3:(y+1)*w*3] for y in range(h)]
    write_png(outp, w, h, rows)

main()
