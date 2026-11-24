import sys, random
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    img = Image.open(inp).convert('RGB')
    w, h = img.size
    n = w*h
    rng = random.Random(12345)
    idx = list(range(n))
    rng.shuffle(idx)
    px = img.load()
    bits = []
    for b in data:
        for k in range(8):
            bits.append((b >> (7-k)) & 1)
    # header: 16-bit length
    ln = len(data)
    hb = []
    for k in range(16):
        hb.append((ln >> (15-k)) & 1)
    bits = hb + bits
    for i, bit in enumerate(bits):
        p = idx[i]
        x, y = p % w, p // w
        r, g, b = px[x, y]
        b = (b & ~1) | bit
        px[x, y] = (r, g, b)
    img.save(out, 'PNG')

main()
