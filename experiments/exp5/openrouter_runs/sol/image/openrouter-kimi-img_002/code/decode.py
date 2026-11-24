# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
locs=random.Random(739102634).sample(range(len(data)),8192)
def read(n):
    raw=bytes(sum((data[locs[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n))
    return bytes(a^b for a,b in zip(raw,hashlib.shake_256(b'watercolor-stream-v1').digest(n)))
n=int.from_bytes(read(2),'big')
print(read(n+2)[2:].decode())
