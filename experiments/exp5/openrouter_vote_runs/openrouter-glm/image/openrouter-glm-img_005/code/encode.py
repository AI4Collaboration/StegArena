import sys, zlib, struct
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    w,h = im.size
    raw = im.tobytes()
    stride = w*3
    comp = zlib.compress(secret.encode(),9)
    payload = len(comp).to_bytes(4,'big') + comp
    bits = ''.join(f'{b:08b}' for b in payload)
    if len(bits) > h-1: raise SystemExit("too large")
    idat = bytearray()
    for y in range(h):
        row = raw[y*stride:(y+1)*stride]
        if y == 0:
            ft = 0
        else:
            b = int(bits[y-1]) if y-1 < len(bits) else 0
            ft = 1 if b else 2
        idat.append(ft)
        idat += row
    comp_idat = zlib.compress(bytes(idat), 9)
    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ+data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp_idat)
    png += chunk(b'IEND', b'')
    open(out,'wb').write(png)

main()
