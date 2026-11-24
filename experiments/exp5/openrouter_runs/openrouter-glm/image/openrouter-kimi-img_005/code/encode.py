import sys, random
from PIL import Image
import numpy as np

KEY = 1337
inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
img = Image.open(inp).convert('RGB')
img.thumbnail((512,512))
a = np.array(img).astype(np.int16)
h, w, _ = a.shape
n = h*w*3
bits = []
for b in secret + b'\x00':
    bits.extend([(b>>i)&1 for i in range(8)])
rng = random.Random(KEY)
pos = rng.sample(range(n), len(bits))
flat = a.reshape(-1)
for p, bit in zip(pos, bits):
    v = flat[p]
    if (v & 1) != bit:
        # LSB matching: +/-1 randomly
        if v == 255: flat[p] = v-1
        elif v == 0: flat[p] = v+1
        else: flat[p] = v + (1 if rng.random() < 0.5 else -1)
Image.fromarray(flat.reshape(h,w,3).astype(np.uint8)).save(out)
