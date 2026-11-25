import sys,zlib
from pnglib import read,positions
w,h,rows,_,_=read(sys.argv[1])
def get(n):
 pos=positions(w,h,n*8);out=bytearray()
 for i in range(0,len(pos),8):
  v=0
  for p in pos[i:i+8]:y,x=divmod(p,w*3);v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return bytes(out)
n=get(1)[0];print(zlib.decompress(get(n+1)[1:]).decode())
