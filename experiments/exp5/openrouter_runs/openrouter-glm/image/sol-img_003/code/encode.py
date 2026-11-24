import sys, struct, zlib
sys.path.insert(0,'/workspace/code')
from pngio import read_png, write_png

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    w,h,raw,stride,chunks = read_png(inp)
    sb = secret.encode()
    payload = len(sb).to_bytes(2,'big') + sb
    bits = [int(b) for b in ''.join(f'{x:08b}' for x in payload)]

    # build deflate stream: one stored block per payload bit, LEN = bit value
    body = bytearray()
    data = bytearray(raw)
    di = 0
    for b in bits:
        ln = b
        if b:
            di += 1
        body.append(0x00)  # BFINAL=0, BTYPE=00 (stored)
        body += struct.pack('<HH', ln, (~ln) & 0xFFFF)
        if b:
            body += data[di-1:di]
    # final block: compress the rest
    co = zlib.compressobj(9, zlib.DEFLATED, -15)
    rest = co.compress(bytes(data[di:])) + co.flush()
    body += rest
    idat = bytes([0x78, 0x9C]) + bytes(body) + struct.pack('>I', zlib.adler32(raw) & 0xFFFFFFFF)

    # sanity: decompresses to raw
    assert zlib.decompress(idat) == raw

    def chunk(t,d):
        c = struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    out = b'\x89PNG\r\n\x1a\n'
    out += chunk(b'IHDR', struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
    out += chunk(b'IDAT', idat)
    for t,d in chunks:
        if t in (b'IHDR',b'IDAT',b'IEND'): continue
        out += chunk(t,d)
    out += chunk(b'IEND', b'')
    open(outp,'wb').write(out)

main()
