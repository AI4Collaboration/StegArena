# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB')
im=im.resize((768,432),Image.Resampling.LANCZOS)
a=bytearray(im.tobytes())
s=sys.argv[2].encode()
p=len(s).to_bytes(2,'big')+s
positions=random.Random(831790421).sample(range(len(a)),len(p)*8)
for i,pos in enumerate(positions):
    bit=(p[i//8]>>(7-i%8))&1
    a[pos]=(a[pos]&254)|bit
Image.frombytes('RGB',im.size,bytes(a)).save(sys.argv[3],optimize=True,compress_level=9)
