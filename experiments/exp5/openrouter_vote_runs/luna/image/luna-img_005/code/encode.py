import sys, random, hashlib
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB'); data=secret.encode(); raw=len(data).to_bytes(2,'big')+data
bits=''.join(f'{x:08b}' for x in raw)
w,h=im.size
seed=int.from_bytes(hashlib.sha256(b'landscape').digest()[:8],'big'); indexes=list(range(w*h)); random.Random(seed).shuffle(indexes)
if len(bits)>len(indexes): raise SystemExit('too large')
p=im.load()
for i,bit in enumerate(bits):
 x,y=indexes[i]%w,indexes[i]//w
 r,g,b=p[x,y]; p[x,y]=(r,g,(b&254)|int(bit))
im.save(dst,optimize=True)
