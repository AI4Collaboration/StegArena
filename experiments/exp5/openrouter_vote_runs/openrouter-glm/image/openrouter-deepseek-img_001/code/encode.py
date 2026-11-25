import sys
from PIL import Image

def positions(w, h, n):
    # deterministic pseudo-random walk over pixels
    total = w*h
    seed = 0x9E3779B97F4A7C15
    step = 1 + (seed % 997)
    pos = seed % total
    seen = set()
    out = []
    while len(out) < n:
        while pos in seen:
            pos = (pos + 1) % total
        seen.add(pos)
        out.append(pos)
        pos = (pos + step) % total
    return out

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    data = len(secret).to_bytes(4, 'big') + secret
    bits = ''.join(f'{b:08b}' for b in data)
    for bit, p in zip(bits, positions(w, h, len(bits))):
        x, y = p % w, p // w
        r, g, b = px[x, y]
        px[x, y] = (r, g, (b & 0xFE) | int(bit))
    im.save(outp, 'PNG', optimize=True)

if __name__ == '__main__':
    main()
