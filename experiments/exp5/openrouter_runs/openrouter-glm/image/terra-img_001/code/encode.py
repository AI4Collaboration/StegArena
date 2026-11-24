import sys, hashlib, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    data = secret.encode('utf-8')
    # header: 4-byte length + data
    payload = len(data).to_bytes(4, 'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    rng = random.Random('steg-key-v1')
    positions = []
    seen = set()
    while len(positions) < len(bits):
        x = rng.randrange(w); y = rng.randrange(h); c = rng.randrange(3)
        if (x,y,c) not in seen:
            seen.add((x,y,c)); positions.append((x,y,c))
    for bit, (x,y,c) in zip(bits, positions):
        r,g,b = px[x,y]
        v = [r,g,b][c]
        v = (v & 0xFE) | int(bit)
        col = (v, g, b) if c==0 else ((r, v, b) if c==1 else (r, g, v))
        px[x,y] = col
    im.save(outp, 'PNG')

main()
