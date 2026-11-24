import sys
from pngutil import read
_,_,filters=read(sys.argv[1])
def get(n):
 out=bytearray()
 for j in range(0,n*8,8):
  v=0
  for f in filters[j:j+8]:v=(v<<1)|(f==4)
  out.append(v)
 return bytes(out)
n=int.from_bytes(get(2),'big');print(get(n+2)[2:].decode())
