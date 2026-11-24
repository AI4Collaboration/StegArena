import sys
from PIL import Image
import numpy as np
from common import gen_positions

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    data = secret.encode('utf-8')
    im = Image.open(inp).convert('RGB')
    a = np.array(im)
    h, w, _ = a.shape
    bits = []
    for byte in data:
        for i in range(8):
            bits.append((byte >> (7 - i)) & 1)
    header = len(data)
    hb = [(header >> (31 - i)) & 1 for i in range(32)]
    allbits = hb + bits
    n = h * w * 3
    if len(allbits) > n:
        raise SystemExit("too large")
    positions = gen_positions(n, len(allbits))
    flat = a.reshape(-1, 3)
    for pos, bit in zip(positions, allbits):
        flat[pos // 3, pos % 3] = (flat[pos // 3, pos % 3] & 0xFE) | bit
    Image.fromarray(a).save(out, format='PNG')

main()
