import sys, hashlib, random
from PIL import Image
src, secret, dst = sys.argv[1:4]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=secret.encode()
payload=len(raw).to_bytes(4,'big')+raw
bits=[(b >> i)&1 for b in payload for i in range(7,-1,-1)]
# Disperse sparse bit changes over blue channel, using deterministic permutation.
r=random.Random(0x5A17C0DE)
indices=r.sample(range(w*h), len(bits))
pix=im.load()
for idx,bit in zip(indices,bits):
 x,y=idx%w,idx//w
 rr,g,bb=pix[x,y]
 pix[x,y]=(rr,g,(bb&254)|bit)
im.save(dst,format='PNG',optimize=True)
