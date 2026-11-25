import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2,'big') + data
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b >> (7-i)) & 1)
    im = Image.open(inp).convert('RGB')
    w,h = im.size
    px = im.load()
    cands = []
    for y in range(1, h-1):
        for x in range(1, w-1):
            p = px[x,y]
            g = 0
            for q in (px[x+1,y], px[x-1,y], px[x,y+1], px[x,y-1]):
                g += abs(q[0]-p[0])+abs(q[1]-p[1])+abs(q[2]-p[2])
            if g >= 300:
                cands.append(y*w+x)
    rng = random.Random(0x5eed)
    positions = rng.sample(cands, len(bits))
    for pos, bit in zip(positions, bits):
        x, y = pos % w, pos // w
        r,g,b = px[x,y]
        b = (b & 0xFE) | bit
        px[x,y] = (r,g,b)
    im.save(outp)

main()
