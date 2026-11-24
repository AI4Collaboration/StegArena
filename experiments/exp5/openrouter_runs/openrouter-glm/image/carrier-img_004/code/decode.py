import sys
from PIL import Image
import numpy as np
from common import gen_positions

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    a = np.array(im)
    h, w, _ = a.shape
    n = h * w * 3
    positions = gen_positions(n, 32)
    header = 0
    flat = a.reshape(-1, 3)
    for pos in positions:
        header = (header << 1) | (int(flat[pos // 3, pos % 3]) & 1)
    if header == 0 or header > 10000:
        print("no message"); return
    positions = gen_positions(n, 32 + header * 8)
    bits = [int(flat[p // 3, p % 3]) & 1 for p in positions[32:]]
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    sys.stdout.write(out.decode('utf-8') + "\n")

main()
