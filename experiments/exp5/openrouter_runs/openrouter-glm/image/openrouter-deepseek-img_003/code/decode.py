import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load(); w,h = im.size
    rng = random.Random(1337)
    # need length first: 32 bits
    pos = rng.sample(range(w*h), 4096)
    def bitat(p):
        x,y = p%w, p//w
        return px[x,y][1] & 1
    n = 0
    for i in range(32): n = (n<<1) | bitat(pos[i])
    total = 32 + n*8
    assert total <= 4096
    bits = [bitat(pos[i]) for i in range(total)]
    out = bytearray()
    for i in range(n):
        v = 0
        for j in range(8): v = (v<<1) | bits[32+i*8+j]
        out.append(v)
    print(out.decode())

main()
