import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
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
    hdr = rng.sample(cands, 16)
    ln = 0
    for pos in hdr:
        ln = (ln<<1) | (px[pos % w, pos // w][2] & 1)
    total = 16 + ln*8
    rng = random.Random(0x5eed)
    positions = rng.sample(cands, total)
    bits = [px[pos % w, pos // w][2] & 1 for pos in positions]
    data = bytearray()
    for i in range(ln):
        b = 0
        for j in range(8): b = (b<<1) | bits[16+i*8+j]
        data.append(b)
    print(data.decode('utf-8'))

main()
