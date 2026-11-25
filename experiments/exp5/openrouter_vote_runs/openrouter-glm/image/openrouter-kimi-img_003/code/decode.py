import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    w, h = im.size
    px = im.load()
    rng = random.Random(1337)
    n = w * h
    positions = rng.sample(range(n), 32 + 8 * 256)
    bits = [px[p % w, p // w][2] & 1 for p in positions]
    ln = 0
    for i in range(32):
        ln = (ln << 1) | bits[i]
    out = bytearray()
    for i in range(ln):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[32 + i * 8 + j]
        out.append(b)
    print(out.decode())

main()
