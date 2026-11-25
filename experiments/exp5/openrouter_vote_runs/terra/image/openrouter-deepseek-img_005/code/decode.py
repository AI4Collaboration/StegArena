import sys
from pngutil import read,positions
_,rows,_=read(sys.argv[1]); width=len(rows[0]); pos=positions(rows)
def get(n):
 out=bytearray()
 for i in range(n):
  b=0
  for j in range(8):
   y,x=divmod(pos[i*8+j],width); b=(b<<1)|(rows[y][x]&1)
  out.append(b)
 return out
n=int.from_bytes(get(2),'big'); print(get(n+2)[2:].decode())
