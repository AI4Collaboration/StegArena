# /// script
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
a=Image.open(sys.argv[1]).convert('RGB').tobytes()
pos=random.Random(193887421).sample(range(len(a)),8192)
def read(start,count):
    out=bytearray(count)
    for i,p in enumerate(pos[start:start+count*8]):
        out[i//8]|=(a[p]&1)<<(7-i%8)
    return out
n=int.from_bytes(read(0,2),'big')
print(read(16,n).decode())
