import sys, random
from PIL import Image

KEY = 0x5eed1234
POOL = 200000

def positions():
    r = random.Random(KEY)
    return r.sample(range(POOL), POOL)

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    img = Image.open(inp).convert('RGB')
    w, h = img.size
    px = img.load()
    data = secret + b'\x00'
    bits = []
    for b in data:
        for i in range(8):
            bits.append((b >> (7 - i)) & 1)
    total = w * h * 3
    assert total >= POOL, "image too small"
    pos = positions()
    for bit, p in zip(bits, pos):
        i = p // 3; c = p % 3
        x, y = i % w, i // w
        r, g, b = px[x, y]
        if c == 0: r = (r & 0xFE) | bit
        elif c == 1: g = (g & 0xFE) | bit
        else: b = (b & 0xFE) | bit
        px[x, y] = (r, g, b)
    img.save(outp)

main()
