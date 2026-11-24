# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=bytearray(im.tobytes())
payload=sys.argv[2].encode()
payload=len(payload).to_bytes(2,'big')+payload
rng=random.Random(75319482)
positions=rng.sample(range(len(a)),len(payload)*8)
for i,p in enumerate(positions):
    a[p]=(a[p]&254)|((payload[i//8]>>(7-i%8))&1)
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
