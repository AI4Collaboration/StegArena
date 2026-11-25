import sys
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()+b'\0'
bits=''.join(f'{b:08b}' for b in data)
pix=im.load(); w,h=im.size
if len(bits)>w*h*3: raise ValueError('message too long')
i=0
for y in range(h):
 for x in range(w):
  if i>=len(bits): break
  p=list(pix[x,y])
  for c in range(3):
   if i>=len(bits): break
   p[c]=(p[c]&254)|int(bits[i]); i+=1
  pix[x,y]=tuple(p)
 if i>=len(bits): break
im.save(out,format='PNG',compress_level=9)
