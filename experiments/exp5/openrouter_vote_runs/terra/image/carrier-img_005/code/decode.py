import sys
from common import read,positions
_,rows,_=read(sys.argv[1]); pos=positions(rows); width=len(rows[0])
def byte():
 v=0
 for _ in range(8):
  y,x=divmod(next(pos),width); v=(v<<1)|(rows[y][x]&1)
 return v
n=(byte()<<8)|byte(); print(bytes(byte() for _ in range(n)).decode())
