import sys
from pngutil import read,positions
w,h,rows,_,_=read(sys.argv[1]); gen=positions(w*h*3)
def getbyte():
 v=0
 for _ in range(8):
  x=next(gen); y,i=divmod(x,w*3); v=(v<<1)|(rows[y][i]&1)
 return v
n=getbyte(); b=bytes(getbyte() for _ in range(n)); print('flag{'+b[1:].hex()+'}' if b[0]==1 else b[1:].decode())
