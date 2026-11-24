# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy"]
# ///
import sys, random, struct
from PIL import Image
import numpy as np

MAGIC = b"STG2"
SEED = 20240917

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    a = np.array(im)
    h, w, c = a.shape
    total = h * w * c
    flat = a.reshape(-1)

    def fetch(n):
        rng = random.Random(SEED)
        seen = set(); pos = []
        while len(pos) < n:
            p = rng.randrange(total)
            if p not in seen:
                seen.add(p); pos.append(p)
        pos = np.array(pos, dtype=np.int64)
        return ((flat[pos] >> 2) & 1).astype(np.uint8)

    hdr = np.packbits(fetch(64)).tobytes()
    if hdr[:4] != MAGIC:
        print("NOT FOUND"); return
    ln = struct.unpack(">I", hdr[4:])[0]
    # regenerate positions for header then continue same rng sequence
    rng = random.Random(SEED)
    seen = set(); pos = []
    need = 64 + 8 * ln
    while len(pos) < need:
        p = rng.randrange(total)
        if p not in seen:
            seen.add(p); pos.append(p)
    pos = np.array(pos, dtype=np.int64)
    allbits = ((flat[pos] >> 2) & 1).astype(np.uint8)
    body = np.packbits(allbits[64:]).tobytes()
    print(body.decode())

main()
