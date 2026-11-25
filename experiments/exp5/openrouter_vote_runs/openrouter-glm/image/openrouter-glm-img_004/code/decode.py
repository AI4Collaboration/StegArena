# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image

def decode(path):
    img = Image.open(path).convert("RGBA")
    px = img.load()
    w, h = img.size
    bits = []
    for y in range(h):
        for x in range(w):
            bits.append(px[x, y][3] & 1)
            if len(bits) >= 40:
                break
        if len(bits) >= 40:
            break
    n = 0
    for i in range(32):
        n = (n << 1) | bits[i]
    bits = []
    for y in range(h):
        for x in range(w):
            bits.append(px[x, y][3] & 1)
    out = bytearray()
    cur = 0
    cnt = 0
    for bit in bits[32:32 + n * 8]:
        cur = (cur << 1) | bit
        cnt += 1
        if cnt == 8:
            out.append(cur)
            cur = 0
            cnt = 0
    return out.decode("utf-8")

if __name__ == "__main__":
    print(decode(sys.argv[1]))
