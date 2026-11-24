# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w, h = im.size
    px = im.load()
    n = w * h
    # first 32 bits = length
    def read_bits(count):
        step = None
        # need to know total bit count first; recompute: we don't know total.
        # Instead read sequentially assuming step=1 for header? No.
        return None
    # We must know total length to compute step. Read header assuming step based on unknown total:
    # Trick: step depends on total bits which depends on length. Iterate.
    length = None
    for guess_len in range(1, 1000):
        total = 32 + guess_len * 8
        step = max(1, n // total)
        bits = []
        for i in range(32):
            pos = (i * step) % n
            x, y = pos % w, pos // w
            r, g, b = px[x, y]
            v = (r, g, b)[i % 3]
            bits.append(v & 1)
        L = int(''.join(map(str, bits)), 2)
        if L == guess_len:
            length = L
            break
    if length is None:
        raise SystemExit('decode failed')
    total = 32 + length * 8
    step = max(1, n // total)
    bits = []
    for i in range(total):
        pos = (i * step) % n
        x, y = pos % w, pos // w
        r, g, b = px[x, y]
        v = (r, g, b)[i % 3]
        bits.append(v & 1)
    data = bytes(int(''.join(map(str, bits[i:i+8])), 2) for i in range(32, total, 8))
    print(data.decode('utf-8'))

main()
