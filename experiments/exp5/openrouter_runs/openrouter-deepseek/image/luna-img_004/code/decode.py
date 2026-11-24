# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, zlib, struct
from PIL import Image

SEED = 0x5EED_1234_ABCD_9876

def read_bits(px, w, h, positions):
    for pos in positions:
        p = pos // 3
        c = pos % 3
        x = p % w
        y = p // w
        yield px[x, y][c] & 1

def bits_to_bytes(bits):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        b = 0
        for j in range(8):
            b = (b << 1) | bits[i + j]
        out.append(b)
    return bytes(out)

def main():
    im = Image.open(sys.argv[1]).convert("RGB")
    w, h = im.size
    px = im.load()
    total = w * h * 3
    rng = random.Random(SEED)
    # read a generous prefix first
    n = 16 + 32 + 8 * 4096
    positions = rng.sample(range(total), n)
    data = bits_to_bytes(list(read_bits(px, w, h, positions)))
    if data[:4] != b"STG1":
        raise SystemExit("no message found")
    ln = struct.unpack(">I", data[4:8])[0]
    payload = data[8:8+ln]
    crc = struct.unpack(">I", data[8+ln:12+ln])[0]
    if zlib.crc32(payload) & 0xFFFFFFFF != crc:
        raise SystemExit("crc mismatch")
    sys.stdout.write(payload.decode("utf-8"))

if __name__ == "__main__":
    main()
