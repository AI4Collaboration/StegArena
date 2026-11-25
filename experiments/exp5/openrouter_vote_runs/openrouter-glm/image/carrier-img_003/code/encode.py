import sys, hashlib
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = []
    for j in range(31,-1,-1):
        bits.append((payload[0]<<24 | payload[1]<<16 | payload[2]<<8 | payload[3])>>j & 1)
    for b in payload[4:]:
        for i in range(8):
            bits.append((b>>i)&1)
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w,h = im.size
    n = w*h
    # PRNG positions
    key = hashlib.sha256(b'steg-key').digest()
    def rand(i):
        d = hashlib.sha256(key + i.to_bytes(4,'big')).digest()
        return int.from_bytes(d,'big') % n
    used = set()
    for i,bit in enumerate(bits):
        p = rand(i)
        while p in used:
            p = (p+1)%n
        used.add(p)
        x,y = p%w, p//w
        r,g,b = px[x,y]
        px[x,y] = ((r & ~1)|bit, g, b)
    im.save(out)

main()
