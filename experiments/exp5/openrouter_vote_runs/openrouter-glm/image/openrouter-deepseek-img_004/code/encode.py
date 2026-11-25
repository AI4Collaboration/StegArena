import sys, random
from PIL import Image
import numpy as np

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    im = Image.open(inp).convert('RGB')
    arr = np.array(im).astype(np.int16)
    h, w, _ = arr.shape
    n = h*w*3
    rng = random.Random(1337)
    positions = list(range(n))
    rng.shuffle(positions)
    positions = positions[:len(bits)]
    flat = arr.reshape(-1,3)
    for bit, pos in zip(bits, positions):
        px = pos//3; ch = pos%3
        v = int(flat[px,ch])
        b = int(bit)
        if (v & 1) != b:
            # LSB matching: +/-1 randomly, clamp at 0/255
            if v == 0: d = 1
            elif v == 255: d = -1
            else: d = rng.choice((1,-1))
            flat[px,ch] = v + d
    Image.fromarray(flat.reshape(h,w,3).astype(np.uint8)).save(outp)

main()
