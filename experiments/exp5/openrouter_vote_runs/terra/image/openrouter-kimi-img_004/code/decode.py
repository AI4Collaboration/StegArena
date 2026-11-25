import sys,zlib
from pngutil import read,positions
w,h,rows,_,_=read(sys.argv[1]); pos=positions(w,h)
def getbyte(k):
 v=0
 for p in pos[k*8:k*8+8]:
  y,x=divmod(p,w*3);v=(v<<1)|(rows[y][x]&1)
 return v
n=getbyte(0)*256+getbyte(1)
print(zlib.decompress(bytes(getbyte(i+2) for i in range(n))).decode())
