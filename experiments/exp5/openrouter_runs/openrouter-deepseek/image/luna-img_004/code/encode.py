# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, zlib, struct
from PIL import Image

SEED = 0x5EED_1234_ABCD_9876

def bits_from_bytes(data: bytes):
    for b in data:
        for i in range(7, -1, -1):
            yield (b >> i) & 1

def main():
    inp, secret, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    im = Image.open(inp).convert("RGB")
    w, h = im.size
    px = im.load()
    payload = secret.encode("utf-8")
    header = b"STG1" + struct.pack(">I", len(payload)) + payload
    header += struct.pack(">I", zlib.crc32(payload) & 0xFFFFFFFF)
    bits = list(bits_from_bytes(header))
    total = w * h * 3
    rng = random.Random(SEED)
    positions = rng.sample(range(total), len(bits))
    for pos, bit in zip(positions, bits):
        p = pos // 3
        c = pos % 3
        x = p % w
        y = p // w
        v = list(px[x, y])
        v[c] = (v[c] & 0xFE) | bit
        px[x, y] = tuple(v)
    im.save(outp, format="PNG", optimize=True)

if __name__ == "__main__":
    main()
