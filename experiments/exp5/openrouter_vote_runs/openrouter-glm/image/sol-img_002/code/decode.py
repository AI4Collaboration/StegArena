import sys, hashlib, numpy as np
from PIL import Image

def positions(arr, n):
    base = (arr & 0xFE).tobytes()
    seed = int.from_bytes(hashlib.sha256(base).digest()[:8], 'big')
    rng = np.random.default_rng(seed)
    return rng.permutation(arr.size)[:n]

def main():
    arr = np.array(Image.open(sys.argv[1]).convert('RGB'), dtype=np.uint8)
    flat = arr.reshape(-1)
    hdr = positions(arr, 16)
    ln = int.from_bytes(np.packbits(flat[hdr] & 1).tobytes(), 'big')
    idx = positions(arr, 16 + ln*8)
    bits = flat[idx] & 1
    data = np.packbits(bits).tobytes()
    sys.stdout.write(data[2:2+ln].decode())

main()
