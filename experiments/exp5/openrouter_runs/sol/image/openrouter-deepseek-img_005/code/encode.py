# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB'); b=bytearray(im.tobytes())
p=secret.encode(); p=len(p).to_bytes(2,'big')+p
r=random.Random(51937812); pos=r.sample(range(len(b)),len(p)*8)
for j,i in enumerate(pos):
 bit=(p[j//8]>>(7-j%8))&1
 if b[i]%2!=bit: b[i]+=1 if b[i]==0 else -1 if b[i]==255 else r.choice([-1,1])
Image.frombytes('RGB',im.size,bytes(b)).save(out)
