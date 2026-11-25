import sys
from pnglib import load,positions
w,h,_,_,rows=load(sys.argv[1]); pos=positions(w,h)
def byte():
 v=0
 for _ in range(8):
  p=next(pos); y,x=divmod(p,w*3); v=(v<<1)|(rows[y][x]&1)
 return v
n=(byte()<<8)|byte(); print(bytes(byte() for _ in range(n)).decode())
