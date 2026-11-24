import sys, random, struct
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
idx=list(range(w*h)); random.Random(0x51a7).shuffle(idx); pix=im.load()
def byteat(pos):
 b=0
 for j in range(8):
  i=idx[pos+j]; y,x=divmod(i,w); b=(b<<1)|(pix[x,y][1]&1)
 return b
n=struct.unpack('>I',bytes(byteat(j*8) for j in range(4)))[0]
print(bytes(byteat((j+4)*8) for j in range(n)).decode(),end='')
