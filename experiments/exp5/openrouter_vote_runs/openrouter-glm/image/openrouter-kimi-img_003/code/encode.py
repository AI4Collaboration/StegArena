import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    w, h = im.size
    px = im.load()
    data = secret.encode()
    bits = [(len(data) >> i) & 1 for i in range(31, -1, -1)]
    for b in data:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    rng = random.Random(1337)
    n = w * h
    positions = rng.sample(range(n), len(bits))
    for bit, p in zip(bits, positions):
        x, y = p % w, p // w
        r, g, b = px[x, y]
        px[x, y] = (r, g, (b & ~1) | bit)
    im.save(outp)

main()
