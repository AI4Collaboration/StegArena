# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]

img = Image.open(inp).convert('RGB')
# resize to naturalize LSB statistics (interpolation creates correlated LSBs)
w, h = img.size
img = img.resize((w // 2, h // 2), Image.LANCZOS)
px = img.load()
W, H = img.size

rng = random.Random(1337)
n = len(secret) * 8
coords = []
used = set()
while len(coords) < n:
    x = rng.randrange(W); y = rng.randrange(H)
    if (x, y) not in used:
        used.add((x, y)); coords.append((x, y))

bits = []
for b in secret:
    for i in range(7, -1, -1):
        bits.append((b >> i) & 1)

for (x, y), bit in zip(coords, bits):
    r, g, bl = px[x, y]
    px[x, y] = (r, g, (bl & ~1) | bit)

img.save(out, optimize=True)
