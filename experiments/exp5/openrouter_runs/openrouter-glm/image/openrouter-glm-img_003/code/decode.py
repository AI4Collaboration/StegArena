import sys, random
from PIL import Image

def main():
    path = sys.argv[1]
    im = Image.open(path).convert('RGB')
    w, h = im.size
    px = im.load()
    rng = random.Random(0x5eed1234)
    def positions(n):
        out = []
        seen = set()
        while len(out) < n:
            p = rng.randrange(w * h)
            if p in seen: continue
            seen.add(p)
            out.append(p)
        return out
    # generate a generous number of positions in one pass
    pos = positions(32 + 8 * 512)
    def bitat(i):
        p = pos[i]
        x, y = p % w, p // w
        return px[x, y][0] & 1
    ln = 0
    for i in range(32): ln = (ln << 1) | bitat(i)
    assert ln <= 512, ln
    data = bytearray()
    for i in range(ln):
        v = 0
        for j in range(8): v = (v << 1) | bitat(32 + i * 8 + j)
        data.append(v)
    print(data.decode('utf-8'))

main()
