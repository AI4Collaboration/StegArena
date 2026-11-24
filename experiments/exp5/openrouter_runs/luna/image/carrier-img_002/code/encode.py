import sys, hashlib, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()
# fixed key and whitening
key=b'landscape-v1'
stream=b''; i=0
while len(stream)<len(data):
 stream+=hashlib.sha256(key+i.to_bytes(4,'big')).digest(); i+=1
payload=len(data).to_bytes(2,'big')+bytes(a^b for a,b in zip(data,stream))
bits=[(v>>j)&1 for v in payload for j in range(7,-1,-1)]
pix=im.load(); w,h=im.size
coords=[(x,y,c) for y in range(h) for x in range(w) for c in range(3)]
r=random.Random(7654321); r.shuffle(coords)
if len(bits)>len(coords): raise SystemExit('capacity')
for bit,(x,y,c) in zip(bits,coords):
 p=list(pix[x,y]); p[c]=(p[c]&254)|bit; pix[x,y]=tuple(p)
im.save(dst,format='PNG',optimize=True)
