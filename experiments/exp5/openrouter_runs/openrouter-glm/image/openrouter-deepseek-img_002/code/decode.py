import sys
from PIL import Image
import numpy as np

f = sys.argv[1]
im = Image.open(f).convert('RGB')
a = np.array(im)
h, w, _ = a.shape
flat = a.reshape(-1,3)
rng = np.random.default_rng(1337)

def readbits(n):
    idx = rng.choice(h*w, size=n, replace=False)
    return [int(flat[p,2] & 1) for p in idx]

bits = readbits(32)
length = 0
for b in bits: length = (length<<1)|b
bits = readbits(32 + length*8)[32:]
data = bytearray()
for i in range(length):
    v=0
    for b in bits[i*8:(i+1)*8]: v=(v<<1)|b
    data.append(v)
print(data.decode())
