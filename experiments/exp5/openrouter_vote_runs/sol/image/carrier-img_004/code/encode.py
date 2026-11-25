# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random, struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
a=bytearray(im.tobytes())
m=sys.argv[2].encode(); payload=struct.pack('>I',len(m))+m
positions=random.Random(314159).sample(range(len(a)),len(payload)*8)
for j,p in enumerate(positions):
    a[p]=(a[p]&254)|((payload[j//8]>>(7-j%8))&1)
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3])
