import sys
from pngutil import read,positions
_,w,h,rows,_=read(sys.argv[1]); it=positions(w,h)
def byte():
 n=0
 for _ in range(8):
  p=next(it); y,x=divmod(p,w*3); n=(n<<1)|(rows[y][x]&1)
 return n
length=(byte()<<8)|byte(); print(bytes(byte() for _ in range(length)).decode())
