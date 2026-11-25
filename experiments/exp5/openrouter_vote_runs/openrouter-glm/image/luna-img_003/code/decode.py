import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w,h = im.size
    px = im.load()
    n = w*h*3
    rng = random.Random(1337421199)
    # read header bits (32 bits length)
    def read_bits(count, start_idx):
        positions = None
        # regenerate full sample deterministically
        return positions
    # total possible: we don't know length ahead; sample generously
    maxbits = 4*8 + 512*8
    positions = rng.sample(range(n), maxbits)
    vals = []
    for pos in positions:
        p = pos//3; c = pos%3
        x,y = p % w, p // w
        vals.append(px[x,y][c] & 1)
    bits = ''.join(map(str,vals))
    length = int(bits[:32],2)
    data = bytes(int(bits[32+8*i:40+8*i],2) for i in range(length))
    print(data.decode('utf-8'))

main()
