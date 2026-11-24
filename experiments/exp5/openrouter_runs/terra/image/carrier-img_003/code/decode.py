import sys
from common import read,positions
_,rows,_=read(sys.argv[1]); stride=len(rows[0]); pos=positions(rows,16)
def get(pp):
 out=bytearray()
 for j,p in enumerate(pp):
  if j%8==0:out.append(0)
  y,x=divmod(p,stride); out[-1]=(out[-1]<<1)|(rows[y][x]&1)
 return bytes(out)
n=int.from_bytes(get(pos),'big'); assert n<=65535
print(get(positions(rows,(n+2)*8))[2:].decode())
