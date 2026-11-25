import sys, random
from PIL import Image

def positions(n, count):
    rng = random.Random(20240607)
    seen=set(); out=[]
    while len(out)<count:
        p = rng.randrange(n)
        if p not in seen:
            seen.add(p); out.append(p)
    return out

def main():
    img = Image.open(sys.argv[1]).convert('RGB')
    px = img.load(); w,h = img.size; n=w*h
    def read_bytes(nbytes):
        bits=[]
        for pos in positions(n, nbytes*8):
            x,y = pos%w, pos//w
            bits.append(px[x,y][0]&1)
        out=bytearray()
        for i in range(nbytes):
            v=0
            for j in range(8): v |= bits[i*8+j]<<j
            out.append(v)
        return out
    hdr = read_bytes(2)
    ln = (hdr[0]<<8)|hdr[1]
    data = read_bytes(ln)[ln-2:] if False else read_bytes(ln+2)[2:]
    print(data.decode('utf-8'))

main()
