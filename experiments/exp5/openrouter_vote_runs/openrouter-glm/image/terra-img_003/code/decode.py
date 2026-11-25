import sys, hashlib
from PIL import Image
import numpy as np

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    a = np.array(im)
    h, w, _ = a.shape
    rng = np.random.default_rng(int(hashlib.sha256(b'seed').hexdigest()[:16], 16))
    perm = rng.permutation(h*w)
    flat = a.reshape(-1, 3)
    hb = np.array([flat[perm[i], 2] & 1 for i in range(32)], dtype=np.uint8)
    n = int(np.packbits(hb).view(np.uint32)[0])
    bits = np.array([flat[perm[i], 2] & 1 for i in range(32, 32+n)], dtype=np.uint8)
    print(np.packbits(bits).tobytes().decode('utf-8'))

main()
