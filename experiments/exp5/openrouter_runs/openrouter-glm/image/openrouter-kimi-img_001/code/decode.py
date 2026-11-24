# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

im = Image.open(sys.argv[1]).convert('RGB')
w,h = im.size
px = im.load()
n = w*h
for slen in range(1,300):
    r2 = random.Random(20240915)
    positions=set()
    while len(positions) < slen*8:
        positions.add(r2.randrange(n))
    bits=[]
    for pos in sorted(positions):
        y,x = divmod(pos,w)
        bits.append((px[x,y][2]>>1)&1)
    b=0; out=bytearray()
    for i,bit in enumerate(bits):
        b |= bit<<(i%8)
        if i%8==7:
            out.append(b); b=0
    try:
        s=out.decode()
        if s.startswith('flag{') and s.endswith('}'):
            print(s); break
    except Exception:
        pass
