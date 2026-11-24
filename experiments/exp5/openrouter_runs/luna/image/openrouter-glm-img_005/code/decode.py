import sys,random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; p=im.load()
indices=list(range(w*h)); random.Random(0x51a7).shuffle(indices)
pos=0
def read(n):
 global pos
 out=0
 for i in range(n):
  x,y=indices[pos]%w,indices[pos]//w; pos+=1
  out=(out<<1)|(p[x,y][1]&1)
 return out
length=read(16); raw=bytes(read(8) for _ in range(length)); print(raw.decode(),end='')
