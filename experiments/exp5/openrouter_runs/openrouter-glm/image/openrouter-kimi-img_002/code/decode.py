import sys, random
from PIL import Image

SEED = 1337

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w,h = im.size
    n = w*h
    px = im.load()
    rng = random.Random(SEED)
    # read first 32 positions for length
    positions = []
    # need deterministic order: sample enough
    # length unknown; sample incrementally is tricky, so sample full? Instead: use rng to generate stream of unique positions
    seen = set()
    def next_pos():
        while True:
            p = rng.randrange(n)
            if p not in seen:
                seen.add(p); return p
    bits = []
    for _ in range(32):
        p = next_pos(); x,y = p%w, p//w
        bits.append(px[x,y][2] & 1)
    ln = 0
    for b in bits: ln = (ln<<1)|b
    total = 32 + ln*8
    for _ in range(ln*8):
        p = next_pos(); x,y = p%w, p//w
        bits.append(px[x,y][2] & 1)
    data = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(32,total,8))
    print(data.decode('utf-8'))
main()
