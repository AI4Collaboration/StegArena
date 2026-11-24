import sys,random
from pngutil import read
_,w,h,rows,_=read(sys.argv[1]);rng=random.Random(0x521e08d31);positions=rng.sample(range(w*h*3),65536)
def byte(i):
 v=0
 for p in positions[i*8:i*8+8]:
  y,x=divmod(p,w*3);v=(v<<1)|(rows[y][x]&1)
 return v
n=(byte(0)<<8)|byte(1)
print(bytes(byte(i+2) for i in range(n)).decode())
