import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA'); data=sys.argv[2].encode(); payload=len(data).to_bytes(2,'big')+data
p=list(im.getdata()); bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
if len(bits)>len(p): raise ValueError('too long')
for i,b in enumerate(bits):
 r,g,bl,a=p[i]; p[i]=(r,g,bl,(a&254)|b)
im.putdata(p); im.save(sys.argv[3],format='PNG',compress_level=9)
