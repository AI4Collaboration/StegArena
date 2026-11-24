# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(inp).convert('RGB')
w,h = im.size
px = im.load()
rng = random.Random(1337)
# 1) randomize all LSBs (bit 0) of every channel to destroy any existing LSB payload
for y in range(h):
    for x in range(w):
        r,g,b = px[x,y]
        px[x,y] = (r ^ rng.getrandbits(1), g ^ rng.getrandbits(1), b ^ rng.getrandbits(1))
# 2) embed secret in bit 1 of blue channel at sparse pseudo-random positions
bits=[]
for c in secret.encode():
    for i in range(8):
        bits.append((c>>i)&1)
r2 = random.Random(20240915)
n = w*h
positions=set()
while len(positions) < len(bits):
    positions.add(r2.randrange(n))
for bit,pos in zip(bits, sorted(positions)):
    y,x = divmod(pos,w)
    r,g,b = px[x,y]
    b = (b & ~2) | (bit<<1)
    px[x,y] = (r,g,b)
im.save(outp)
