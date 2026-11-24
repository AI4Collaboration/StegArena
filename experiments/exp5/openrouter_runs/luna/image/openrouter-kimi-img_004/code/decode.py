import sys, random, hashlib
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; p=im.load()
rng=random.Random(int.from_bytes(hashlib.sha256(b'quiet-pixel-channel-v1').digest()[:8],'big'))
coords=list(range(w*h)); rng.shuffle(coords)
def read(n):
 out=bytearray()
 for j in range(0,n,8):
  v=0
  for i in range(j,min(j+8,n)):
   x=coords[i]%w; y=coords[i]//w
   v=(v<<1)|(p[x,y][2]&1)
  out.append(v)
 return out
n=int.from_bytes(read(16),'big'); print(bytes(read((n+2)*8)[2:2+n]).decode())
