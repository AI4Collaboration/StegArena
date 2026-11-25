# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def bits_of(data: bytes):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    payload = b"STEG1" + len(secret.encode()).to_bytes(2, "big") + secret.encode()
    im = Image.open(inp).convert("RGBA")
    px = im.load()
    w, h = im.size
    n = w * h
    rng = random.Random(1234567890)
    positions = rng.sample(range(n), len(payload) * 8)
    for pos, bit in zip(positions, bits_of(payload)):
        x, y = pos % w, pos // w
        r, g, b, a = px[x, y]
        a = (a | 1) if bit else (a & ~1 & 0xFF)
        px[x, y] = (r, g, b, a)
    im.save(outp, format="PNG", optimize=True)

if __name__ == "__main__":
    main()
