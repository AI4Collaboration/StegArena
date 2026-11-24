import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size;p=im.load()
r=random.Random(0x5A17); inds=list(range(w*h));r.shuffle(inds)
def getbyte(start):
 v=0
 for i in range(8):
  idx=inds[start+i];v=(v<<1)|(p[idx%w,idx//w][2]&1)
 return v
n=(getbyte(0)<<8)|getbyte(8)
print(bytes(getbyte(16+i*8) for i in range(n)).decode())
