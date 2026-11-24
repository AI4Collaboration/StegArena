import sys, hashlib
from PIL import Image
import numpy as np

inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
im = Image.open(inp).convert('RGB')
a = np.array(im, dtype=np.uint8)
flat = a.reshape(-1)
total = len(flat)

seed = int.from_bytes(hashlib.sha256(b'steg-v1').digest()[:8], 'big')
perm = np.random.default_rng(seed).permutation(total)

data = len(secret).to_bytes(4, 'big') + secret
bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
for i, b in enumerate(bits):
    p = perm[i]
    flat[p] = (flat[p] & 0xFE) | int(b)
Image.fromarray(a).save(out)
