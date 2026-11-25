# /// script
# dependencies = ["pillow"]
# ///
import sys, random, hashlib, io
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
buf=io.BytesIO()
im.save(buf,format='JPEG',quality=80)
buf.seek(0)
im=Image.open(buf).convert('RGB')
a=bytearray(im.tobytes())
payload=sys.argv[2].encode()
data=len(payload).to_bytes(2,'big')+payload
rng=random.Random(193887421)
pos=rng.sample(range(len(a)),8192)[:len(data)*8]
for i,p in enumerate(pos):
    b=(data[i//8]>>(7-i%8))&1
    a[p]=(a[p]&254)|b
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
