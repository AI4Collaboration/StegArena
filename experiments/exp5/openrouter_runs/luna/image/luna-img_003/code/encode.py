import sys, random
from PIL import Image
src, secret, out = sys.argv[1:4]
im=Image.open(src).convert('RGB')
raw=secret.encode()
payload=len(raw).to_bytes(2,'big')+raw
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
# Scatter across all channel samples using reproducible permutation.
count=im.width*im.height*3
r=random.Random(0x71a94f)
indices=r.sample(range(count),len(bits))
pix=im.load()
for idx,bit in zip(indices,bits):
    p=idx//3; c=idx%3; x=p%im.width; y=p//im.width
    q=list(pix[x,y]); q[c]=(q[c]&254)|bit; pix[x,y]=tuple(q)
im.save(out,format='PNG',optimize=True)
