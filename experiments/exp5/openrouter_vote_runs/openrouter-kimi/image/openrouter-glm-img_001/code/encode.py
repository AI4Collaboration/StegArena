# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys, random
import numpy as np
from PIL import Image

src, secret, dst = sys.argv[1:4]
data = secret.encode()
payload = len(data).to_bytes(2, 'big') + data
bits = np.array([(b >> (7-i)) & 1 for b in payload for i in range(8)], dtype=np.uint8)
im = Image.open(src).convert('RGB')
a = np.asarray(im, dtype=np.float64)
y = 0.299*a[:,:,0] + 0.587*a[:,:,1] + 0.114*a[:,:,2]
h,w = y.shape
bh,bw = h//8,w//8
C = np.array([[np.cos((2*x+1)*k*np.pi/16) * (np.sqrt(1/8) if k==0 else 0.5) for x in range(8)] for k in range(8)])
rng = random.Random(0x51A7E)
blocks = rng.sample(range(bh*bw), len(bits))
q = 40.0
u,v = 3,4
for n,bit in zip(blocks,bits):
    by,bx = divmod(n,bw)
    block = y[by*8:by*8+8,bx*8:bx*8+8]
    d = C @ block @ C.T
    z = d[u,v]/q
    target = round(z)
    if target % 2 != bit: target += 1 if z >= target else -1
    d[u,v] = target*q
    y[by*8:by*8+8,bx*8:bx*8+8] = C.T @ d @ C
out = a.copy()
delta = y - (0.299*a[:,:,0] + 0.587*a[:,:,1] + 0.114*a[:,:,2])
out += delta[:,:,None]
Image.fromarray(np.clip(np.rint(out),0,255).astype(np.uint8),'RGB').save(dst,'PNG')
