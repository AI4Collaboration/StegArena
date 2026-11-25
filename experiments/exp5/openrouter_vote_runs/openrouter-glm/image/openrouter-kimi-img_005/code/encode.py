# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert('RGB')
    w, h = im.size
    px = im.load()
    data = secret.encode()
    payload = len(data).to_bytes(4,'big') + data
    bits = ''.join(f'{b:08b}' for b in payload)
    n = w*h
    positions = list(range(n))
    random.Random(1337).shuffle(positions)
    for i, b in enumerate(bits):
        idx = positions[i]
        x, y = idx % w, idx // w
        r, g, bl = px[x, y]
        v = int(b)
        if r & 1 != v:
            r ^= 1
        px[x, y] = (r, g, bl)
    im.save(outp)

main()
