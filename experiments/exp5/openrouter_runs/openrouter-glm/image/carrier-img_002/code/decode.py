import sys, random
from PIL import Image

KEY = 0x5eed1234
POOL = 200000

def main():
    img = Image.open(sys.argv[1]).convert('RGB')
    w, h = img.size
    px = img.load()
    total = w * h * 3
    r = random.Random(KEY)
    pos = r.sample(range(POOL), POOL)
    out = bytearray(); cur = 0; n = 0
    for p in pos:
        i = p // 3; c = p % 3
        x, y = i % w, i // w
        v = px[x, y][c]
        cur = (cur << 1) | (v & 1); n += 1
        if n == 8:
            if cur == 0:
                print(out.decode()); return
            out.append(cur); cur = 0; n = 0
    print(out.decode())

main()
