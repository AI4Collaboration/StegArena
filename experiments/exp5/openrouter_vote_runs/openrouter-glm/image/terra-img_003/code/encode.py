import sys, struct, zlib, hashlib
from PIL import Image
import numpy as np

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    a = np.array(im)
    h, w, _ = a.shape
    data = secret.encode('utf-8')
    bits = np.unpackbits(np.frombuffer(data, dtype=np.uint8))
    n = len(bits)
    rng = np.random.default_rng(int(hashlib.sha256(b'seed').hexdigest()[:16], 16))
    perm = rng.permutation(h*w)
    hb = np.unpackbits(np.array([n], dtype=np.uint32).view(np.uint8))
    allbits = np.concatenate([hb, bits])
    flat = a.reshape(-1, 3)
    for i, b in enumerate(allbits):
        p = perm[i]
        flat[p, 2] = (flat[p, 2] & 0xFE) | int(b)
    Image.fromarray(a).save(out, 'PNG')

main()
