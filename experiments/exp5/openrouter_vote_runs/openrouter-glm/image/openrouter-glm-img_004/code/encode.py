# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys
from PIL import Image

def encode(inp, secret, outp):
    img = Image.open(inp).convert("RGBA")
    px = img.load()
    w, h = img.size
    data = secret.encode("utf-8")
    bits = []
    for b in data:
        bits += [(b >> i) & 1 for i in range(7, -1, -1)]
    n = len(data)
    hdr = [(n >> i) & 1 for i in range(31, -1, -1)]
    allbits = hdr + bits
    if len(allbits) > w * h:
        raise SystemExit("image too small")
    idx = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if idx < len(allbits):
                a = (a & 0xFE) | allbits[idx]
                idx += 1
            px[x, y] = (r, g, b, a)
    img.save(outp, "PNG")

if __name__ == "__main__":
    encode(sys.argv[1], sys.argv[2], sys.argv[3])
