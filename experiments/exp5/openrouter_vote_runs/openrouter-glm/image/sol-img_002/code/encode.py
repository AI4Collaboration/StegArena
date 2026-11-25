import sys, hashlib, numpy as np
from PIL import Image

def positions(arr, n):
    base = (arr & 0xFE).tobytes()
    seed = int.from_bytes(hashlib.sha256(base).digest()[:8], 'big')
    rng = np.random.default_rng(seed)
    return rng.permutation(arr.size)[:n]

def main():
    inp, secret, out = sys.argv[1], sys.argv[2].encode(), sys.argv[3]
    im = Image.open(inp).convert('RGB')
    arr = np.array(im, dtype=np.uint8)
    payload = len(secret).to_bytes(2, 'big') + secret
    bits = np.unpackbits(np.frombuffer(payload, dtype=np.uint8))
    idx = positions(arr, len(bits))
    flat = arr.reshape(-1)
    flat[idx] = (flat[idx] & 0xFE) | bits
    Image.fromarray(arr).save(out, 'PNG')

main()
