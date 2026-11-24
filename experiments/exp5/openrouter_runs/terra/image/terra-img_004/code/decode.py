import sys,struct
from encode import read,positions
w,h,rows,_,_=read(sys.argv[1]); pos=positions(w,h,16)
def extract(ps):
 out=bytearray()
 for i in range(0,len(ps),8):
  v=0
  for p in ps[i:i+8]:
   y,x=divmod(p,w*3); v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return bytes(out)
n=struct.unpack('>H',extract(pos))[0]; assert n<10000
print(extract(positions(w,h,(n+2)*8))[2:].decode())
