# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image

def read(data,count):
    pos=random.Random(7813042981).sample(range(len(data)),count*8)
    out=bytearray(count)
    for i,p in enumerate(pos):out[i//8]|=(data[p]&1)<<(7-i%8)
    return bytes(a^b for a,b in zip(out,hashlib.shake_256(b'waterfall-colour-v1').digest(count)))
data=Image.open(sys.argv[1]).convert('RGB').tobytes()
# random.sample's prefix is stable at these small sample sizes
size=int.from_bytes(read(data,2),'big')
print(read(data,size+2)[2:].decode())
