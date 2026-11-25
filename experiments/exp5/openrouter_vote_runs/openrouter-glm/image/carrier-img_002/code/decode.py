# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            v = (v << 1) | bits[i + j]
        out.append(v)
    return bytes(out)

def main():
    path = sys.argv[1]
    im = Image.open(path).convert("RGBA")
    px = im.load()
    w, h = im.size
    n = w * h
    rng = random.Random(1234567890)
    positions = rng.sample(range(n), 7 * 8)
    bits = [px[p % w, p // w][3] & 1 for p in positions]
    hdr = to_bytes(bits)
    assert hdr[:5] == b"STEG1", "no hidden data"
    ln = int.from_bytes(hdr[5:7], "big")
    rng2 = random.Random(1234567890)
    positions = rng2.sample(range(n), (7 + ln) * 8)
    bits = [px[p % w, p // w][3] & 1 for p in positions]
    data = to_bytes(bits)
    print(data[7:7 + ln].decode())

if __name__ == "__main__":
    main()
