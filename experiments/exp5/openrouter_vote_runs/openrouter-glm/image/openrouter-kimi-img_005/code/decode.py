# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    im = Image.open(sys.argv[1]).convert('RGB')
    w, h = im.size
    px = im.load()
    n = w*h
    positions = list(range(n))
    random.Random(1337).shuffle(positions)
    def bit(i):
        idx = positions[i]
        x, y = idx % w, idx // w
        return px[x, y][0] & 1
    length = 0
    for i in range(32):
        length = (length<<1) | bit(i)
    bits = ''.join(str(bit(32+i)) for i in range(length*8))
    data = bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8))
    print(data.decode())

main()
