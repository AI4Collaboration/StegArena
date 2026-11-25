# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
data=Image.open(sys.argv[1]).convert('RGB').tobytes()
r=random.Random(98172531)
seen=set()
def read_byte():
    b=0
    for _ in range(8):
        p=r.randrange(len(data))
        while p in seen: p=r.randrange(len(data))
        seen.add(p)
        b=(b<<1)|(data[p]&1)
    return b
length=(read_byte()<<8)|read_byte()
print(bytes(read_byte() for _ in range(length)).decode())
