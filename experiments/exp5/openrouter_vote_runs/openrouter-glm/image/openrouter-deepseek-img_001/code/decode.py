import sys
from PIL import Image

def positions(w, h, n):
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
    im = Image.open(sys.argv[1]).convert('RGB')
    w, h = im.size
    px = im.load()
    hdr = positions(w, h, 32)
    hb = ''.join(str(px[p % w, p // w][2] & 1) for p in hdr)
    ln = int(hb, 2)
    body = positions(w, h, 32 + ln*8)[32:]
    bb = ''.join(str(px[p % w, p // w][2] & 1) for p in body)
    data = bytes(int(bb[i:i+8], 2) for i in range(0, len(bb), 8))
    print(data.decode())

if __name__ == '__main__':
    main()
