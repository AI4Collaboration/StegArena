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


def bits_of(payload):
    L = len(payload)
    bits = [(L >> i) & 1 for i in range(31, -1, -1)]
    for byte in payload:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    return bits


def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    arr = np.asarray(im).astype(np.float64)
    Y = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    h, w = Y.shape
    by, bx = h // 8, w // 8
    total = by * bx
    bits = bits_of(secret.encode('utf-8'))
    need = len(bits) * REP
    if need > total:
        raise SystemExit('image too small')
    rng = random.Random(SEED)
    idx = rng.sample(range(total), total)
    Yn = Y.copy()
    for bi, bit in enumerate(bits):
        for r in range(REP):
            k = idx[bi * REP + r]
            y0 = (k // bx) * 8
            x0 = (k % bx) * 8
            B = Yn[y0:y0 + 8, x0:x0 + 8]
            C = D @ B @ D.T
            c = C[U, V]
            base = np.floor(c / Q) * Q
            C[U, V] = base + (0.75 * Q if bit else 0.25 * Q)
            B2 = D.T @ C @ D
            Yn[y0:y0 + 8, x0:x0 + 8] = np.round(B2)
    delta = Yn - Y
    outarr = np.clip(np.round(arr + delta[:, :, None]), 0, 255).astype(np.uint8)
    Image.fromarray(outarr, 'RGB').save(out, 'JPEG', quality=95, subsampling=0)


if __name__ == '__main__':
    main()
