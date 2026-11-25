# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    px = im.load()
    w, h = im.size
    data = secret.encode("utf-8")
    payload = len(data).to_bytes(4, "big") + data
    bits = "".join(f"{b:08b}" for b in payload)
    n = len(bits)
    rng = random.Random(1337)
    positions = []
    seen = set()
    while len(positions) < n:
        p = (rng.randrange(w), rng.randrange(h))
        if p not in seen:
            seen.add(p)
            positions.append(p)
    for (x, y), b in zip(positions, bits):
        r, g, bl = px[x, y]
        v = int(b)
        if (r & 1) != v:
            r ^= 1
        px[x, y] = (r, g, bl)
    im.save(outp, "PNG")

if __name__ == "__main__":
    main()
