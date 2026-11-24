import sys
from PIL import Image
import numpy as np

inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(inp).convert('RGB')
a = np.array(im).astype(np.uint8)
h, w, _ = a.shape

data = secret.encode()
length = len(data)
bits = []
for b in np.frombuffer(length.to_bytes(4,'big'), dtype=np.uint8):
    bits += [(b>>i)&1 for i in range(7,-1,-1)]
for b in data:
    bits += [(b>>i)&1 for i in range(7,-1,-1)]

rng = np.random.default_rng(1337)
idx = rng.choice(h*w, size=len(bits), replace=False)

flat = a.reshape(-1,3)
for i, bit in enumerate(bits):
    p = idx[i]
    flat[p,2] = (flat[p,2] & 0xFE) | bit

Image.fromarray(a).save(out)
