import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); msg=sys.argv[2].encode(); bits=''.join(f'{b:08b}' for b in len(msg).to_bytes(2,'big')+msg)
p=im.load(); w,h=im.size
if len(bits)>w*h: raise ValueError('too long')
for i,b in enumerate(bits):
 x,y=i%w,i//w; r,g,bl=p[x,y]; p[x,y]=(r,g,(bl&254)|int(b))
im.save(sys.argv[3],format='PNG',optimize=True)
