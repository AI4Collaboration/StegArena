# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
b=Image.open(sys.argv[1]).convert('RGB').tobytes()
# sample uses a size-independent prefix for this small payload
rng=random.Random(91278643)
positions=rng.sample(range(len(b)),16)
def extract(pos):
    out=bytearray()
    for i in range(0,len(pos),8):
        v=0
        for p in pos[i:i+8]: v=(v<<1)|(b[p]&1)
        out.append(v)
    return bytes(out)
n=int.from_bytes(extract(positions),'big')
positions=random.Random(91278643).sample(range(len(b)),(n+2)*8)
print(extract(positions)[2:].decode())
