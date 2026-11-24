import sys, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()
payload=len(data).to_bytes(4,'big')+data
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
pix=im.load(); w,h=im.size
# keyed pseudorandom distribution in blue channel
r=random.Random(0x51A7)
inds=r.sample(range(w*h),len(bits))
for idx,b in zip(inds,bits):
 x,y=idx%w,idx//w; p=list(pix[x,y]); p[2]=(p[2]&254)|b; pix[x,y]=tuple(p)
im.save(dst,format='PNG',optimize=True)
