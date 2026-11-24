import sys, random
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
w,h = im.size
px = im.load()
key = b'stable-seed-key-2024'
rng = random.Random(20240601)
n = w*h*3
chosen = []
seen = set()
while len(chosen) < 4096:
    p = rng.randrange(n)
    if p in seen: continue
    seen.add(p); chosen.append(p)
bits = ''
for pos in chosen:
    p, c = divmod(pos, 3)
    y, x = divmod(p, w)
    bits += str(px[x,y][c] & 1)
    if len(bits) % 8 == 0 and bits[-8:] == '00000000':
        enc = bytes(int(bits[i:i+8],2) for i in range(0,len(bits)-8,8))
        print(bytes(b ^ key[i % len(key)] for i,b in enumerate(enc)).decode())
        sys.exit()
