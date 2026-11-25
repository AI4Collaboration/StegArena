import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    w, h = im.size
    px = im.load()
    n = w*h
    rng = random.Random(0xC0FFEE)
    positions = rng.sample(range(n), 32 + 8*1024)  # upper bound
    chans = [rng.randrange(3) for _ in positions]
    def read(k):
        vals = []
        for pos, c in zip(positions[:k], chans[:k]):
            x, y = pos % w, pos // w
            vals.append(px[x, y][c] & 1)
        return vals
    length = 0
    for v in read(32):
        length = (length << 1) | v
    vals = read(32 + length*8)[32:]
    data = bytes(int("".join(map(str, vals[8*i:8*i+8])), 2) for i in range(length))
    print(data.decode("utf-8"))

main()
