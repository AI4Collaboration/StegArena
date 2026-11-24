import sys,hashlib
from common import read,positions
w,h,rows,_,_=read(sys.argv[1]); pos=positions(w,h,min(w*h*3,16+65535*8))
def byte(i):
 v=0
 for p in pos[i*8:i*8+8]:
  y,x=divmod(p,w*3); v=(v<<1)|(rows[y][x]&1)
 return v
n=byte(0)*256+byte(1); stream=hashlib.shake_256(b'watercolor ink landscape').digest(n)
sys.stdout.write(bytes(byte(i+2)^stream[i] for i in range(n)).decode()+'\n')
