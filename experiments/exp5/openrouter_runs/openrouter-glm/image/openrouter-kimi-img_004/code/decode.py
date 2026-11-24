import sys, random
from PIL import Image

def main():
    f = sys.argv[1]
    img = Image.open(f).convert('RGB')
    w, h = img.size
    n = w*h
    rng = random.Random(12345)
    idx = list(range(n))
    rng.shuffle(idx)
    px = img.load()
    def getbit(i):
        p = idx[i]
        x, y = p % w, p // w
        return px[x, y][2] & 1
    ln = 0
    for k in range(16):
        ln = (ln << 1) | getbit(k)
    out = bytearray()
    for j in range(ln):
        b = 0
        for k in range(8):
            b = (b << 1) | getbit(16 + j*8 + k)
        out.append(b)
    print(out.decode('utf-8'))

main()
