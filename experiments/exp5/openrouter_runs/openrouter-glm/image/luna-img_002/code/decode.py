import sys
from PIL import Image
from encode_helpers import idx_stream

def main():
    path = sys.argv[1]
    im = Image.open(path).convert('RGB')
    px = im.load()
    w, h = im.size
    n = w*h
    idxs = idx_stream(n, 32)
    L = 0
    for idx in idxs:
        x = idx % w; y = idx // w
        L = (L<<1) | (px[x,y][2] & 1)
    idxs2 = idx_stream(n, 32 + L*8)
    out = bytearray()
    for i in range(L):
        v = 0
        for idx in idxs2[32+i*8:32+i*8+8]:
            x = idx % w; y = idx // w
            v = (v<<1) | (px[x,y][2] & 1)
        out.append(v)
    print(out.decode('utf-8'))

main()
