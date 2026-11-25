import sys, random
from PIL import Image

def candidates(im, n):
    w, h = im.size
    rng = random.Random(20240517)
    seen = set()
    out = []
    while len(out) < n:
        p = rng.randrange(w*h)
        if p not in seen:
            seen.add(p)
            out.append(p)
    return out

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    data = secret.encode('utf-8')
    ln = len(data)
    bits = [(ln >> i) & 1 for i in range(32)]
    for b in data:
        bits += [(b >> i) & 1 for i in range(8)]
    # generate candidates lazily
    rng = random.Random(20240517)
    seen = set()
    def next_cand():
        while True:
            p = rng.randrange(w*h)
            if p not in seen:
                seen.add(p)
                return p
    for bit in bits:
        while True:
            p = next_cand()
            x, y = p % w, p // w
            if (px[x, y][2] & 1) == bit:
                break
    im.save(outp, 'PNG')

main()
