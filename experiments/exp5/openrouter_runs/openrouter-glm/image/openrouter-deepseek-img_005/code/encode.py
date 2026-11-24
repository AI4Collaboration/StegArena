# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    px = im.load()
    w, h = im.size
    payload = secret.encode()
    bits = []
    for b in payload:
        for i in range(8):
            bits.append((b >> i) & 1)
    rng = random.Random(1337)
    n = w * h
    positions = rng.sample(range(n), len(bits))
    for bit, pos in zip(bits, positions):
        x, y = pos % w, pos // w
        r, g, b = px[x, y]
        b = (b & 0xFE) | bit
        px[x, y] = (r, g, b)
    im.save(out, 'PNG', optimize=False)

main()
