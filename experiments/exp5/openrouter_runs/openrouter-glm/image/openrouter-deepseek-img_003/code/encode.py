import sys, random
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert('RGB')
    px = im.load(); w,h = im.size
    data = len(secret).to_bytes(4,'big') + secret
    bits = []
    for b in data:
        for i in range(8): bits.append((b>>(7-i))&1)
    rng = random.Random(1337)
    positions = rng.sample(range(w*h), len(bits))
    for bit,(p) in zip(bits, positions):
        x, y = p % w, p // w
        r,g,b = px[x,y]
        # embed in green channel LSB
        g = (g & 0xFE) | bit
        px[x,y] = (r,g,b)
    im.save(out, 'PNG')

main()
