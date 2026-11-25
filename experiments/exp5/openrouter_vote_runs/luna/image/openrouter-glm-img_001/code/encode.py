import sys
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB')
bits=''.join(f'{x:08b}' for x in secret.encode())
pix=im.load(); w,h=im.size
# Encode one bit per selected channel in first pixels; minimal imperceptible perturbation.
i=0
for y in range(h):
 for x in range(w):
  if i>=len(bits): break
  r,g,b=pix[x,y]; v=(r,g,b); c=i%3
  v=list(v); v[c]=(v[c]&254)|int(bits[i]); pix[x,y]=tuple(v); i+=1
 if i>=len(bits): break
if i<len(bits): raise SystemExit('image too small')
im.save(out,format='PNG',optimize=True)
