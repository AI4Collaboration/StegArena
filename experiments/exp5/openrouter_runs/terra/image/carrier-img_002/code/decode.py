import sys
from common import read,positions
w,h,rows,_,_=read(sys.argv[1]); ps=positions(w,h,16)
def extract(ps):
 out=bytearray()
 for i,p in enumerate(ps):
  y,x=divmod(p,w*3)
  if i%8==0: out.append(0)
  out[-1]=(out[-1]<<1)|(rows[y][x]&1)
 return out
n=int.from_bytes(extract(ps),'big'); assert n<=4096
print(extract(positions(w,h,(n+2)*8))[2:].decode())
