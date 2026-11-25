import sys
from PIL import Image

def main():
    img = Image.open(sys.argv[1]).convert('RGB')
    px = img.load()
    w, h = img.size
    total = w * h
    N = 70
    n = N * 8
    step = total // n
    bits = []
    for k in range(n):
        idx = k * step
        x, y = idx % w, idx // w
        bits.append(px[x, y][0] & 1)
    out = bytearray()
    for i in range(0, n, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    print(out.decode('utf-8'))

main()
