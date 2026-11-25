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
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    img = Image.open(inp).convert('RGB')
    px = img.load(); w,h = img.size
    payload = len(data).to_bytes(2,'big') + data
    bits=[]
    for b in payload:
        for i in range(8): bits.append((b>>i)&1)
    for pos,bit in zip(positions(w*h, len(bits)), bits):
        x,y = pos%w, pos//w
        r,g,b = px[x,y]
        px[x,y] = ((r&0xFE)|bit, g, b)
    img.save(out, 'PNG')

main()
