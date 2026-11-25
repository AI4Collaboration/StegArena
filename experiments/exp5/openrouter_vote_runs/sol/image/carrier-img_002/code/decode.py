# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
data=im.tobytes()
from encode import positions
ps=positions(len(data),16)
head=bytearray(2)
for i,p in enumerate(ps):
    head[i//8]|=(data[p]&1)<<(7-i%8)
mask=hashlib.shake_256(b'fjord-light-v1').digest(2)
n=int.from_bytes(bytes(a^b for a,b in zip(head,mask)),'big')
count=n+2
raw=bytearray(count)
for i,p in enumerate(positions(len(data),count*8)):
    raw[i//8]|=(data[p]&1)<<(7-i%8)
mask=hashlib.shake_256(b'fjord-light-v1').digest(count)
raw=bytes(a^b for a,b in zip(raw,mask))
print(raw[2:].decode())
