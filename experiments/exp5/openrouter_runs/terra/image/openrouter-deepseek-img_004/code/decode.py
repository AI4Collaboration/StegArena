import sys
from pngutil import read,positions
cs,rows,filters=read(sys.argv[1]); width=len(rows[0]); ps=positions(rows,16)
def extract(ps):
 out=bytearray()
 for i in range(0,len(ps),8):
  v=0
  for p in ps[i:i+8]:
   y,x=divmod(p,width); v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return bytes(out)
n=int.from_bytes(extract(ps),'big'); assert n<=65535
print(extract(positions(rows,(n+2)*8))[2:].decode())
