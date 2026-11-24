import sys, random
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); rng=random.Random(0x51A7E)
idx=list(range(im.width*im.height*3)); rng.shuffle(idx); p=im.load()
def read(n):
 s=''
 for k in idx[:n]:
  px,r=divmod(k,3); x,y=px%im.width,px//im.width
  s+=str(p[x,y][r]&1)
 return s
ln=int(read(16),2); bits=read(16+ln*8)[16:]
print(bytes(int(bits[i:i+8],2) for i in range(0,len(bits),8)).decode())
