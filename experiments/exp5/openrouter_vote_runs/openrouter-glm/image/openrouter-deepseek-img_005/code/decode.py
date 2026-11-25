# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    px = im.load()
    w, h = im.size
    rng = random.Random(1337)
    seen = set()
    def nextbit():
        while True:
            p = (rng.randrange(w), rng.randrange(h))
            if p not in seen:
                seen.add(p)
                return px[p[0], p[1]][0] & 1
    length = 0
    for _ in range(32):
        length = (length << 1) | nextbit()
    data = bytearray()
    for _ in range(length):
        b = 0
        for _ in range(8):
            b = (b << 1) | nextbit()
        data.append(b)
    print(data.decode("utf-8"))

if __name__ == "__main__":
    main()
