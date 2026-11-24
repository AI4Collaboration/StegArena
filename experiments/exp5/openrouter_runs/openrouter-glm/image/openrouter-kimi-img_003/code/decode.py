# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

img = Image.open(sys.argv[1]).convert('RGB')
px = img.load(); W, H = img.size
rng = random.Random(1337)
n = 71 * 8  # length marker: we store length? use fixed search
# recover length by reading until we can parse flag{...}
coords = []
used = set()
while len(coords) < 1024 * 8:
    x = rng.randrange(W); y = rng.randrange(H)
    if (x, y) not in used:
        used.add((x, y)); coords.append((x, y))
    if len(coords) % 8 == 0 and len(coords) >= 40:
        bits = [px[x,y][2] & 1 for x, y in coords]
        by = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
        if b'}' in by:
            s = by.split(b'}')[0] + b'}'
            print(s.decode())
            sys.exit(0)
print("NOT FOUND", file=sys.stderr); sys.exit(1)
