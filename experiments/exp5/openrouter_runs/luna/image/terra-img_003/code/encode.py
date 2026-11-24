import sys,struct
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB'); data=secret.encode(); payload=struct.pack('>I',len(data))+data
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]; p=im.load();w,h=im.size;N=w*h
if len(bits)>N: raise SystemExit('capacity')
# Encode using the second-lowest bit of red; preserve all RGB LSBs.
for i,bit in enumerate(bits):
 pos=i*N//len(bits);x=pos%w;y=pos//w;r,g,b=p[x,y]
 if ((r>>1)&1)!=bit:
  r=(r+2 if r<=253 else r-2)
 p[x,y]=(r,g,b)
im.save(out,format='PNG',optimize=True)
