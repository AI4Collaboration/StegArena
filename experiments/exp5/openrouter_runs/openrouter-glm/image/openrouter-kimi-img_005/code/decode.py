import sys, random
from PIL import Image
import numpy as np
KEY = 1337
a = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.int16)
h,w,_ = a.shape
n = h*w*3
rng = random.Random(KEY)
pos = rng.sample(range(n), 8*200)
flat = a.reshape(-1)
bits = [int(flat[p]) & 1 for p in pos]
out = bytearray()
for i in range(0, len(bits), 8):
    b = 0
    for j in range(8):
        b |= bits[i+j]<<j
    if b == 0: break
    out.append(b)
print(out.decode())
