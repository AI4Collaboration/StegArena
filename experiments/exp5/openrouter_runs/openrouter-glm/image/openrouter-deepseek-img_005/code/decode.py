# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    px = im.load()
    w, h = im.size
    rng = random.Random(1337)
    n = w * h
    # need count: read bits until we have flag closing brace; read generous amount
    count = 600
    positions = rng.sample(range(n), count)
    bits = [px[pos % w, pos // w][2] & 1 for pos in positions]
    out = bytearray()
    for i in range(0, count - 7, 8):
        v = 0
        for j in range(8):
            v |= bits[i + j] << j
        out.append(v)
    s = out.decode('latin1')
    start = s.find('flag{')
    end = s.find('}', start)
    print(s[start:end+1])

main()
