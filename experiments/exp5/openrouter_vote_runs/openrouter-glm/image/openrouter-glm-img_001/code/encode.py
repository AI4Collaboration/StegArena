import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    secret = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    rnd = random.Random(0xa11ce)
    data = len(secret).to_bytes(4,'big') + secret
    bits = ''.join(f'{b:08b}' for b in data)
    # choose positions in locally high-variance areas, spread out
    positions = []
    candidates = rnd.sample(range(w*h), min(w*h, 200000))
    used = set()
    for pos in candidates:
        if len(positions) >= len(bits): break
        x, y = pos % w, pos // w
        if x < 2 or x >= w-2 or y < 2 or y >= h-2: continue
        # local variance in red channel
        vals = [px[x+dx, y+dy][0] for dx in (-2,-1,0,1,2) for dy in (-2,-1,0,1,2)]
        mean = sum(vals)/len(vals)
        var = sum((v-mean)**2 for v in vals)/len(vals)
        if var < 30: continue
        if any((abs(pos//w - q//w) < 4 and abs(pos%w - q%w) < 4) for q in used): continue
        used.add(pos); positions.append(pos)
    for pos, bit in zip(positions, bits):
        x, y = pos % w, pos // w
        r, g, b = px[x, y]
        v = int(bit)
        if (r & 1) != v:
            d = 1 if rnd.random() < 0.5 else -1
            nr = r + d
            if nr < 0: nr = r + 1
            if nr > 255: nr = r - 1
            px[x, y] = (nr, g, b)
    im.save(outp, 'PNG')

main()
