import sys
from common import read,positions
_,rows,_=read(sys.argv[1]); stride=len(rows[0]); ps=positions(rows,16)
def get(ps):
 b=bytearray(len(ps)//8)
 for i,p in enumerate(ps):
  y,x=divmod(p,stride); b[i//8]|=(rows[y][x]&1)<<(7-i%8)
 return b
n=int.from_bytes(get(ps),'big'); assert n<=10000
print(get(positions(rows,(n+2)*8))[2:].decode())
