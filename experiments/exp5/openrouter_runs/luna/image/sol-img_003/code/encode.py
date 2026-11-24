import sys
from PIL import Image
src,secret,dst=sys.argv[1:]; im=Image.open(src).convert('RGBA'); w,h=im.size
b=len(secret.encode()).to_bytes(2,'big')+secret.encode();bits=[(x>>i)&1 for x in b for i in range(7,-1,-1)];p=im.load()
for i,v in enumerate(bits):
 x=i%w;y=i//w;a=list(p[x,y]); a[3]=254+v;p[x,y]=tuple(a)
im.save(dst,'PNG',optimize=True)
