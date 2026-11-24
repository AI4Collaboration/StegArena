import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); rng=random.Random(0x71a9c3)
coords=[(x,y,c) for y in range(im.height) for x in range(im.width) for c in range(3)]; rng.shuffle(coords); p=im.load()
def get(n):
 out=[]
 for i in range(0,n,8):
  v=0
  for x,y,c in coords[i:i+8]: v=(v<<1)|(p[x,y][c]&1)
  out.append(v)
 return bytes(out)
length=int.from_bytes(get(32),'big')
print(get(32+length*8)[4:].decode(),end='')
