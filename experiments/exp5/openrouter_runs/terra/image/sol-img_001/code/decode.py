import sys
from common import read,positions
w,h,rows,_,_=read(sys.argv[1]); ps=positions(w,h,16+65535*8)
def get(n):
 out=bytearray()
 for j in range(0,n*8,8):
  v=0
  for pos in ps[j:j+8]:
   y,x=divmod(pos,w*3);v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return out
length=int.from_bytes(get(2),'big');print(get(length+2)[2:].decode())
