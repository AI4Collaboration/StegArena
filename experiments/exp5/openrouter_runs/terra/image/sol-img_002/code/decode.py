import sys,struct,hashlib
from pngutil import read,positions
w,h,rows,_,_=read(sys.argv[1]); it=positions(w,h)
def getbyte():
 value=0
 for _ in range(8):
  y,x=divmod(next(it),w*3); value=(value<<1)|(rows[y][x]&1)
 return value
mask=hashlib.shake_256(b'watercolor fjord 2025').digest(8192); i=0
def plain():
 global i
 b=getbyte()^mask[i]; i+=1; return b
n=struct.unpack('>I',bytes(plain() for _ in range(4)))[0]
if n>8188: raise ValueError('invalid length')
print(bytes(plain() for _ in range(n)).decode())
