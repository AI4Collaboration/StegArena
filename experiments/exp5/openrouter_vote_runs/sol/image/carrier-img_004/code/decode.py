# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,struct
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB').tobytes()
# sample prefix is independent of sample length for this sparse payload
r=random.Random(314159)
# random.sample uses a set for sparse samples; reproduce sequential draws
seen=set()
def byte():
    v=0
    for _ in range(8):
        p=r.randrange(len(a))
        while p in seen: p=r.randrange(len(a))
        seen.add(p);v=(v<<1)|(a[p]&1)
    return v
n=struct.unpack('>I',bytes(byte() for _ in range(4)))[0]
if n>100000: raise ValueError('invalid length')
print(bytes(byte() for _ in range(n)).decode())
