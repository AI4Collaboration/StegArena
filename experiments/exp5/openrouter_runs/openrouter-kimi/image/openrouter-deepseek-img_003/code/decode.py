# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
w,h = im.size
rng = random.Random(20250308)
positions = rng.sample(range(w*h), 16+8*256)
pos = positions[:16]
n = 0
for p in pos:
    n = (n << 1) | ((im.getpixel((p%w,p//w))[2] >> 2) & 1)
pos = positions[16:16+8*n]
out = bytearray()
for i in range(0,len(pos),8):
    b=0
    for p in pos[i:i+8]: b=(b<<1)|((im.getpixel((p%w,p//w))[2]>>2)&1)
    out.append(b)
print(out.decode('utf-8'))
