import sys
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode()
# Header length + payload as bits, repeated payload for robust extraction
payload=len(b).to_bytes(2,'big')+b
bits=[(v>>(7-i))&1 for v in payload for i in range(8)]
p=im.load(); w,h=im.size
# Encode in blue-channel LSB at pseudorandom pixels, with positions chosen from seeded permutation.
import random
r=random.Random(0x5A17)
inds=list(range(w*h)); r.shuffle(inds)
if len(bits)>len(inds): raise ValueError('too large')
for idx,bit in zip(inds,bits):
 x=idx%w;y=idx//w
 rr,g,bb=p[x,y]; p[x,y]=(rr,g,(bb&254)|bit)
im.save(dst,format='PNG',optimize=False)
