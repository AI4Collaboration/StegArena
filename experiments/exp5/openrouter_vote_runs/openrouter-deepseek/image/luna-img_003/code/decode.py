import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _boot
_boot.ensure()

import random
import numpy as np
from PIL import Image

SEED = 0x51ED270B
REP = 3
Q = 26.0
U, V = 2, 3

_n = np.arange(8)
D = np.zeros((8, 8))
for _k in range(8):
    _a = np.sqrt(1.0 / 8.0) if _k == 0 else np.sqrt(2.0 / 8.0)
    D[_k, :] = _a * np.cos(np.pi * (2 * _n + 1) * _k / 16.0)


def read_bits(Y, idx, count):
    bx = Y.shape[1] // 8
    out = []
    for bi in range(count):
        votes = 0
        for r in range(REP):
            k = idx[bi * REP + r]
            y0 = (k // bx) * 8
            x0 = (k % bx) * 8
            B = Y[y0:y0 + 8, x0:x0 + 8]
            C = D @ B @ D.T
            c = C[U, V]
            frac = c / Q - np.floor(c / Q)
            votes += 1 if frac > 0.5 else 0
        out.append(1 if votes * 2 > REP else 0)
    return out


def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    arr = np.asarray(im).astype(np.float64)
    Y = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    by, bx = Y.shape[0] // 8, Y.shape[1] // 8
    total = by * bx
    rng = random.Random(SEED)
    idx = rng.sample(range(total), total)
    head = read_bits(Y, idx, 32)
    L = 0
    for b in head:
        L = (L << 1) | b
    if L <= 0 or L > 100000:
        raise SystemExit('bad length %d' % L)
    bits = read_bits(Y, idx, 32 + 8 * L)
    out = bytearray()
    for i in range(32, len(bits), 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    sys.stdout.write(out.decode('utf-8'))


if __name__ == '__main__':
    main()
