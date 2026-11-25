# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
rng=random.Random(981734)
used=set()
def positions(count):
    result=[]
    while len(result)<count:
        p=rng.randrange(len(data))
        if p not in used: result.append(p); used.add(p)
    return result
def read(ps):
    out=bytearray()
    for i in range(0,len(ps),8):
        n=0
        for p in ps[i:i+8]: n=(n<<1)|(data[p]&1)
        out.append(n)
    return bytes(out)
n=int.from_bytes(read(positions(16)),'big')
print('flag{'+read(positions(n*8)).hex()+'}')
