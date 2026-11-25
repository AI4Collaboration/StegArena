# /// script
# dependencies = ["pillow"]
# ///
import sys,random,hashlib
from PIL import Image
src,secret,dst=sys.argv[1:4]; im=Image.open(src).convert('RGB'); data=secret.encode(); stream=b''.join(hashlib.sha256(b'c9f2'+i.to_bytes(4,'big')).digest() for i in range(3));data=bytes(a^b for a,b in zip(data,stream));bits=[(b>>(7-i))&1 for b in data for i in range(8)];rng=random.Random(917263);pos=rng.sample(range(im.width*im.height),len(bits));px=im.load()
for p,bit in zip(pos,bits):
 x,y=p%im.width,p//im.width;r,g,b=px[x,y];px[x,y]=(r,g,(b&254)|bit)
im.save(dst,optimize=True)
