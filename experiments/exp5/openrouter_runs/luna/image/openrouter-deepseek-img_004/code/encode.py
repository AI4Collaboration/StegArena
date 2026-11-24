import sys, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode(); payload=len(data).to_bytes(4,'big')+data
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
rng=random.Random(0x71a9c3)
coords=[(x,y,c) for y in range(im.height) for x in range(im.width) for c in range(3)]
rng.shuffle(coords)
if len(bits)>len(coords): raise SystemExit('image too small')
p=im.load()
for bit,(x,y,c) in zip(bits,coords):
 q=list(p[x,y]); q[c]=(q[c]&254)|bit; p[x,y]=tuple(q)
im.save(dst,format='PNG',optimize=True)
