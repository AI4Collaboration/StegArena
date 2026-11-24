# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
b=bytearray(im.tobytes())
s=sys.argv[2].encode()
payload=len(s).to_bytes(2,'big')+s
mask=hashlib.shake_256(b'alpine-water-v1').digest(len(payload))
payload=bytes(x^y for x,y in zip(payload,mask))
positions=random.Random(27031986).sample(range(len(b)),len(payload)*8)
for j,p in enumerate(positions):
    b[p]=(b[p]&254)|((payload[j//8]>>(7-j%8))&1)
Image.frombytes('RGB',im.size,bytes(b)).save(sys.argv[3])
