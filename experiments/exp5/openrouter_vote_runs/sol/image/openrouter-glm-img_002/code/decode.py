# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
# sample uses an identical selection algorithm for these short payloads.
rng=random.Random(8271503)
positions=rng.sample(range(len(data)), 16)
def unpack(pos):
    out=bytearray()
    for i in range(0,len(pos),8):
        v=0
        for p in pos[i:i+8]:v=(v<<1)|(data[p]&1)
        out.append(v)
    return bytes(out)
n=int.from_bytes(unpack(positions),'big')
positions=random.Random(8271503).sample(range(len(data)),(n+2)*8)
print(unpack(positions)[2:].decode())
