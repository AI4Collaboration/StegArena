import sys, zlib, struct
from PIL import Image

def chunks(tag, data):
    c = tag + data
    return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    raw = im.tobytes()
    rowlen = w*3
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for b in payload:
        for j in range(8):
            bits.append((b >> (7-j)) & 1)
    if len(bits) > h:
        raise SystemExit('image too small')
    out = bytearray()
    bi = 0
    for y in range(h):
        row = raw[y*rowlen:(y+1)*rowlen]
        if bi < len(bits):
            f = 1 if bits[bi] else 0
            bi += 1
        else:
            f = 0
        if f == 0:
            out += b'\x00' + row
        else:
            out += b'\x01'
            prev = bytearray(rowlen)
            cur = bytearray(row)
            filt = bytearray(cur[i] - prev[i] for i in range(rowlen))
            out += filt
    idat = zlib.compress(bytes(out), 9)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunks(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunks(b'IDAT', idat)
    png += chunks(b'IEND', b'')
    open(outp,'wb').write(png)

main()
