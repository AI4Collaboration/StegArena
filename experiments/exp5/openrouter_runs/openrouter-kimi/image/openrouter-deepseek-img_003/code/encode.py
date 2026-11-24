# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    src, secret, dst = sys.argv[1:4]
    data = secret.encode('utf-8')
    payload = len(data).to_bytes(2, 'big') + data
    bits = [(b >> (7-i)) & 1 for b in payload for i in range(8)]
    im = Image.open(src).convert('RGB')
    px = im.load(); w,h = im.size
    rng = random.Random(20250308)
    positions = rng.sample(range(w*h), len(bits))
    for pos, bit in zip(positions, bits):
        x,y = pos % w, pos // w
        r,g,b = px[x,y]
        px[x,y] = (r,g,(b & 251) | (bit << 2))
    im.save(dst, format='PNG', optimize=True)
if __name__ == '__main__': main()
