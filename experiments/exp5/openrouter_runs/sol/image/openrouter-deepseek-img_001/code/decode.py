# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
pos=random.Random(73194261).sample(range(len(data)),8192)
def read(start,n):
    out=bytearray()
    for j in range(start,start+n*8,8):
        b=0
        for p in pos[j:j+8]: b=(b<<1)|(data[p]&1)
        out.append(b)
    return bytes(out)
n=int.from_bytes(read(0,2),'big')
assert n<=1014
msg=read(16,n)
assert read(16+n*8,8)==hashlib.sha256(msg).digest()[:8]
print(msg.decode())
