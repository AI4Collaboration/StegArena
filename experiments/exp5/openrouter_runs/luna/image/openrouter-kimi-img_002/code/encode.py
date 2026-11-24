import sys
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode(); payload=len(b).to_bytes(4,'big')+b
bits=[(x>>i)&1 for x in payload for i in range(7,-1,-1)]
pix=im.load(); w,h=im.size
if len(bits)>w*h*3: raise ValueError('too large')
# embed in blue channel only, changing only necessary lowest bits
n=0
for y in range(h):
 for x in range(w):
  r,g,bl=pix[x,y]
  if n<len(bits): r=(r&254)|bits[n]; n+=1
  pix[x,y]=(r,g,bl)
 if n>=len(bits): break
im.save(out,format='PNG', optimize=True)
