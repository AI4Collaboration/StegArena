import sys
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB'); pix=im.load(); w,h=im.size
msg=secret.encode()+b'\0'; bits=''.join(f'{x:08b}' for x in msg)
if len(bits)>w*h*3: raise ValueError('too large')
i=0
for y in range(h):
 for x in range(w):
  p=list(pix[x,y])
  for c in range(3):
   if i<len(bits): p[c]=(p[c]&254)|int(bits[i]); i+=1
  pix[x,y]=tuple(p)
 if i>=len(bits): break
im.save(dst,'PNG')
