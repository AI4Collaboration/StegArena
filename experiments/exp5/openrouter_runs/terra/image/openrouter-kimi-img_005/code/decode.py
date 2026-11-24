import sys,hashlib,random
from common import read
w,h,rows,_,_=read(sys.argv[1]); indexes=random.Random(31415926).sample(range(w*h*3),2048)
def byte(i):
 v=0
 for k in indexes[i*8:i*8+8]:
  y,x=divmod(k,w*3); v=(v<<1)|(rows[y][x]&1)
 return v
mask=hashlib.shake_256(b'painting-texture-v2').digest(256); n=byte(0)^mask[0]; print(bytes(byte(i+1)^mask[i+1] for i in range(n)).decode())
