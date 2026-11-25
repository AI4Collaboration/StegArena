import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load()
    w, h = im.size
    rng = random.Random(20240517)
    seen = set()
    def next_cand():
        while True:
            p = rng.randrange(w*h)
            if p not in seen:
                seen.add(p)
                return p
    def next_bit():
        while True:
            p = next_cand()
            x, y = p % w, p // w
            return px[x, y][2] & 1
    ln = 0
    for i in range(32):
        ln |= next_bit() << i
    out = bytearray()
    for _ in range(ln):
        b = 0
        for j in range(8):
            b |= next_bit() << j
        out.append(b)
    print(out.decode('utf-8'))

main()
