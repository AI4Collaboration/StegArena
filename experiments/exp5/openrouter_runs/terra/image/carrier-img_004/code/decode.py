import sys
from pngutil import read,positions
w,h,chunks,rows,fs=read(sys.argv[1]); ps=positions(w,h,16)
def getbits(ps):
 out=bytearray()
 for j in range(0,len(ps),8):
  v=0
  for p in ps[j:j+8]:
   y,x=divmod(p,w*3); v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return out
n=int.from_bytes(getbits(ps),'big'); data=getbits(positions(w,h,(n+2)*8)); print(data[2:].decode())
