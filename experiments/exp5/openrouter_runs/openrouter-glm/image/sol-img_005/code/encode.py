import sys, random
from PIL import Image
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(inp).convert('RGB')
w,h = im.size
px = im.load()
key = b'stable-seed-key-2024'
payload = bytes(b ^ key[i % len(key)] for i,b in enumerate(secret.encode()))
bits = ''.join(f'{b:08b}' for b in payload) + '0'*8
rng = random.Random(20240601)
n = w*h*3
chosen = []
seen = set()
while len(chosen) < len(bits):
    p = rng.randrange(n)
    if p in seen: continue
    seen.add(p); chosen.append(p)
for i,pos in enumerate(chosen):
    p, c = divmod(pos, 3)
    y, x = divmod(p, w)
    r,g,b = px[x,y]
    v = [r,g,b]
    v[c] = (v[c] & ~1) | int(bits[i])
    px[x,y] = tuple(v)
im.save(out)
