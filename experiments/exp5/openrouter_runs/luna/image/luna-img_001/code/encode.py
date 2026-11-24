import sys
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode(); payload=len(b).to_bytes(2,'big')+b
bits=''.join(f'{x:08b}' for x in payload)
pix=im.load(); w,h=im.size
if len(bits)>w*h*3: raise SystemExit('too large')
i=0
for y in range(h):
 for x in range(w):
  r,g,bl=pix[x,y]; vals=[r,g,bl]
  for c in range(3):
   if i<len(bits): vals[c]=(vals[c]&254)|int(bits[i]); i+=1
  pix[x,y]=tuple(vals)
 im
 if i>=len(bits): break
im.save(dst,format='PNG', optimize=True)
