import sys,zlib
from common import read,positions
w,h,_,rows=read(sys.argv[1])
def get(nbytes):
 ps=positions(w,h,((nbytes*8+11)//12)*4095);bits=[]
 for g in range((nbytes*8+11)//12):
  s=0
  for j,p in enumerate(ps[g*4095:g*4095+4095],1):
   y,x=divmod(p,w*3)
   if rows[y][x]&1:s^=j
  bits.extend((s>>i)&1 for i in (11,10,9,8,7,6,5,4,3,2,1,0))
 return bytes(sum(bits[k+i]<<(7-i) for i in range(8)) for k in range(0,nbytes*8,8))
n=int.from_bytes(get(2),'big');assert n<=4096
data=get(n+2)[2:]
if data[0]==1:
 k=data[1];secret=data[2:2+k].decode()+'{'+data[2+k:].hex()+'}'
else: secret=zlib.decompress(data[1:]).decode()
print(secret)
