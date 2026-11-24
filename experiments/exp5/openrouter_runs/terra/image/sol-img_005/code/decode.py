import sys,hashlib
from pngutil import read,positions
_,rows,_=read(sys.argv[1]); width=len(rows[0]); inds=positions(rows)
def getbyte(j):
 v=0
 for i in inds[j*8:j*8+8]:
  y,x=divmod(i,width); v=(v<<1)|(rows[y][x]&1)
 return v
n=getbyte(0)*256+getbyte(1); assert n<=8190
print(bytes(getbyte(i+2) ^ hashlib.sha256(b'palette encoding v1'+(i//32).to_bytes(4,'big')).digest()[i%32] for i in range(n)).decode())
