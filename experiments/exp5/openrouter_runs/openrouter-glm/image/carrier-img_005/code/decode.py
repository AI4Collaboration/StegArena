import sys, random
import numpy as np
from PIL import Image

def main():
    path = sys.argv[1]
    im = Image.open(path).convert('RGB')
    arr = np.array(im).astype(np.uint8)
    h, w, _ = arr.shape
    n = h*w*3
    rng = random.Random(1337)
    idx = list(range(n))
    rng.shuffle(idx)
    flat = arr.reshape(-1)
    def read_bits(count):
        out = []
        for k in range(count):
            out.append(flat[idx[k]] & 1)
        return out
    bits = read_bits(32)
    ln = int(''.join(map(str,bits)), 2)
    bits = read_bits(32 + ln*8)
    payload = bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
    print(payload[4:].decode('utf-8'))
main()
