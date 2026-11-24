# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
raw=im.tobytes()
# Sampling is generated with the same full population; first draws are stable.
r=random.Random(813471)
# random.sample uses different algorithms for small vs large samples; payload stays small.
pos=r.sample(range(len(raw)),16)
def read(ps):
    result=bytearray()
    for j in range(0,len(ps),8):
        v=0
        for p in ps[j:j+8]: v=(v<<1)|(raw[p]&1)
        result.append(v)
    return bytes(result)
n=int.from_bytes(read(pos),'big')
pos=random.Random(813471).sample(range(len(raw)),(n+2)*8)
print(read(pos)[2:].decode())
