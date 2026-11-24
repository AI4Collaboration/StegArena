import sys, random, zlib
from PIL import Image

def main():
    src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(src).convert('RGB')
    w, h = im.size
    px = im.load()
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4, 'big') + data
    nbits = len(payload) * 8
    rng = random.Random(0x5eed1234)
    positions = []
    seen = set()
    while len(positions) < nbits:
        p = rng.randrange(w * h)
        if p in seen: continue
        seen.add(p)
        positions.append(p)
    for i, bit in enumerate(range(nbits)):
        p = positions[i]
        x, y = p % w, p // w
        byte = payload[bit // 8]
        b = (byte >> (7 - bit % 8)) & 1
        r, g, bl = px[x, y]
        r = (r & 0xFE) | b
        px[x, y] = (r, g, bl)
    im.save(out, 'PNG')

main()
