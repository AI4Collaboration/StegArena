import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); p=im.load(); w,h=im.size
bits=[]
for y in range(h):
 for x in range(w): bits.append(p[x,y][0]&1)
def take(start,n):
 v=0
 for b in bits[start:start+n]: v=(v<<1)|b
 return v
length=take(0,32); raw=bytes(take(32+i*8,8) for i in range(length))
print(raw.decode())
