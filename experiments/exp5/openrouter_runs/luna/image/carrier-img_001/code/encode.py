# /// script
# dependencies = ["pillow"]
# ///
import sys, random, hashlib
from PIL import Image
src, secret, out = sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=secret.encode('utf-8')
data=len(raw).to_bytes(2,'big')+raw+hashlib.sha256(raw).digest()[:4]
bits=[(b >> k)&1 for b in data for k in range(7,-1,-1)]
coords=[(x,y) for y in range(h) for x in range(w)]
random.Random('image-message-v1').shuffle(coords)
p=im.load()
for bit,(x,y) in zip(bits,coords):
 r,g,b=p[x,y]; p[x,y]=(r,g,(b&254)|bit)
im.save(out,format='PNG',optimize=True)
