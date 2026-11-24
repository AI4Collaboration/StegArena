import sys, random
from PIL import Image
src, message, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=message.encode()
payload=len(data).to_bytes(2,'big')+data
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
r=random.Random(739182)
indices=r.sample(range(im.width*im.height*3),len(bits)*3)
pix=im.load(); w=im.width
for j,bit in enumerate(bits):
 for idx in indices[j*3:j*3+3]:
  x=(idx//3)%w; y=(idx//3)//w; c=idx%3
  p=list(pix[x,y]); p[c]=(p[c]&254)|bit; pix[x,y]=tuple(p)
im.save(dst,format='PNG',optimize=True)
