import sys, hashlib
from PIL import Image
import numpy as np

im = Image.open(sys.argv[1]).convert('RGB')
flat = np.array(im, dtype=np.uint8).reshape(-1)
total = len(flat)
seed = int.from_bytes(hashlib.sha256(b'steg-v1').digest()[:8], 'big')
perm = np.random.default_rng(seed).permutation(total)

def read(n, off):
    return np.packbits((flat[perm[off:off+n]] & 1).astype(np.uint8)).tobytes()

ln = int.from_bytes(read(32, 0), 'big')
print(read(ln*8, 32).decode(), end='')
