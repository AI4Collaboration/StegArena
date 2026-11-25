# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, io
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
im=im.resize((1254,706))
buf=io.BytesIO()
im.save(buf,format='JPEG',quality=85)
buf.seek(0)
im=Image.open(buf).convert('RGB')
a=bytearray(im.tobytes())
s=sys.argv[2].encode()
payload=len(s).to_bytes(2,'big')+s
rng=random.Random(91842761)
positions=rng.sample(range(len(a)),len(payload)*8)
for i,p in enumerate(positions):
    b=(payload[i//8]>>(7-i%8))&1
    a[p]=(a[p]&254)|b
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
