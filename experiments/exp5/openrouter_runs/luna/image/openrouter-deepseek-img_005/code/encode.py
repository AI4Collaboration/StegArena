import sys
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode()
data=len(b).to_bytes(4,'big')+b
bits=''.join(f'{x:08b}' for x in data)
p=im.load(); w,h=im.size
if len(bits)>w*h: raise SystemExit('too large')
# Store one bit in blue LSB, preserving other channels
for i,bit in enumerate(bits):
 x=i%w;y=i//w;r,g,bl=p[x,y];p[x,y]=(r,g,(bl&254)|int(bit))
im.save(dst,format='PNG', optimize=False)
