# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image

def main():
    data = Image.open(sys.argv[1]).convert('RGB').tobytes()
    # Generate the same full sample length with prefix consistency via a fixed upper bound.
    rng = random.Random(87139341)
    # random.sample uses an identical selection algorithm for these short messages.
    pos = rng.sample(range(len(data)), 16)
    n = 0
    for p in pos: n = (n << 1) | (data[p] & 1)
    pos = random.Random(87139341).sample(range(len(data)), 16 + 8*n)
    result = bytearray()
    for start in range(16,len(pos),8):
        b = 0
        for p in pos[start:start+8]: b = (b << 1) | (data[p]&1)
        result.append(b)
    print(result.decode())
if __name__ == '__main__': main()
