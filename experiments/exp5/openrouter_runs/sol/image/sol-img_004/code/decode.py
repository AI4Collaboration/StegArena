# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); a=im.tobytes()
# Sampling a fixed maximum keeps positions independent of message length.
# Encoder uses matching sample length after determining the payload size.
r=random.Random(73182461)
# random.sample's algorithm is stable for small payloads compared with image size.
p=r.sample(range(len(a)),16)
def read(ps):
 bits=[a[i]&1 for i in ps]
 raw=bytes(sum(bits[j+i]<<(7-i) for i in range(8)) for j in range(0,len(bits),8))
 return bytes(v^hashlib.sha256(b'landscape-color-profile'+(i//32).to_bytes(4,'big')).digest()[i%32] for i,v in enumerate(raw))
n=int.from_bytes(read(p),'big')
p=random.Random(73182461).sample(range(len(a)),(n+2)*8)
print(read(p)[2:].decode())
