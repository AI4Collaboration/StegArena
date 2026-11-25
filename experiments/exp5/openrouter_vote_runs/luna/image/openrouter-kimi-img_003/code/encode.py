import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); data=sys.argv[2].encode(); payload=len(data).to_bytes(2,'big')+data
bits=''.join(f'{b:08b}' for b in payload); pix=im.load(); w,h=im.size
if len(bits)>w*h: raise ValueError('too small')
for i,bit in enumerate(bits):
 x=i%w;y=i//w;r,g,b=pix[x,y];pix[x,y]=(r//2*2+int(bit),g,b)
im.save(sys.argv[3],format='PNG')
