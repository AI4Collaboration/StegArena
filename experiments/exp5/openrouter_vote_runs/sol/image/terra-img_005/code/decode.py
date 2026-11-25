# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    data = Image.open(sys.argv[1]).convert('RGB').tobytes()
    # random.sample is prefix-stable for this small sample size.
    rng = random.Random(0x7a5c902ed31)
    positions = rng.sample(range(len(data)), 16)
    n = 0
    for pos in positions: n = (n<<1) | (data[pos]&1)
    rng = random.Random(0x7a5c902ed31)
    positions = rng.sample(range(len(data)), (n+2)*8)
    out = bytearray()
    for i in range(16,len(positions),8):
        v=0
        for pos in positions[i:i+8]: v=(v<<1)|(data[pos]&1)
        out.append(v)
    print(out.decode())
if __name__ == '__main__': main()
