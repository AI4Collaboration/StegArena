import sys, hashlib, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load(); w,h = im.size
    # need secret to derive key... instead derive positions from image-independent key:
    # we can't. So use fixed seed from nothing -> use seed based on length only.
    # Instead: scan all pixels in deterministic order? No.
    # Use seed derived from a fixed constant.
    rng = random.Random('steg-key-v1')
    positions = []
    seen = set()
    # read 32 bits for length first
    def getbits(n):
        nonlocal positions
        while len(positions) < n:
            x = rng.randrange(w); y = rng.randrange(h); c = rng.randrange(3)
            if (x,y,c) not in seen:
                seen.add((x,y,c)); positions.append((x,y,c))
        return ''.join(str(px[x,y][c] & 1) for x,y,c in positions[:n])
    ln = int(getbits(32), 2)
    total = 32 + ln*8
    while len(positions) < total:
        x = rng.randrange(w); y = rng.randrange(h); c = rng.randrange(3)
        if (x,y,c) not in seen:
            seen.add((x,y,c)); positions.append((x,y,c))
    bits = ''.join(str(px[x,y][c] & 1) for x,y,c in positions[:total])
    data = bytes(int(bits[i:i+8],2) for i in range(32, total))
    print(data.decode('utf-8'))

main()
