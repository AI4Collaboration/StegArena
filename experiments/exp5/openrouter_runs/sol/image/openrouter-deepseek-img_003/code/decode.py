# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=im.tobytes()
# sample uses the same draw sequence for small payload lengths.
rng=random.Random(75319482)
positions=rng.sample(range(len(a)),16)
def read(ps):
    out=bytearray()
    for j in range(0,len(ps),8):
        v=0
        for p in ps[j:j+8]: v=(v<<1)|(a[p]&1)
        out.append(v)
    return bytes(out)
n=int.from_bytes(read(positions),'big')
rng=random.Random(75319482)
positions=rng.sample(range(len(a)),(n+2)*8)
print(read(positions)[2:].decode())
