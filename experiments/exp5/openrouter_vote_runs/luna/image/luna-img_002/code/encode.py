import sys,random
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode(); payload=len(b).to_bytes(4,'big')+b
bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
# Deterministic pseudorandom channel permutation
n=im.width*im.height
if len(bits)>n: raise ValueError('too large')
pix=list(im.getdata()); rng=random.Random(729184)
# indexes randomized as stream without huge shuffle
indices=list(range(n)); rng.shuffle(indices)
for idx,bit in zip(indices,bits):
 p=idx;c=2; q=list(pix[p]); q[c]=(q[c]&254)|bit; pix[p]=tuple(q)
im.putdata(pix); im.save(out,'PNG',optimize=True)
