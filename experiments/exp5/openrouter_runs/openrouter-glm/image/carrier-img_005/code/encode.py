import sys, random
import numpy as np
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    arr = np.array(im).astype(np.uint8)
    h, w, _ = arr.shape
    n = h*w*3
    # header: 4 bytes length
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    if len(bits) > n:
        raise SystemExit('too large')
    # PRNG channel selection
    rng = random.Random(1337)
    idx = list(range(n))
    # shuffle is O(n) with n~4.7M, fine
    rng.shuffle(idx)
    flat = arr.reshape(-1)
    for k, b in enumerate(bits):
        p = idx[k]
        flat[p] = (flat[p] & 0xFE) | int(b)
    Image.fromarray(arr).save(outp, format='PNG')
    print('encoded', len(bits), 'bits')
main()
