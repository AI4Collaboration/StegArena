import sys
from encode import read,positions
cs,w,h,rows,filters=read(open(sys.argv[1],'rb').read())
def extract(n):
 out=bytearray((n+7)//8)
 for i,pos in enumerate(positions(w,h,n)):
  y,x=divmod(pos,w*3); out[i//8]|=((rows[y][x]>>3)&1)<<(7-i%8)
 return out
size=int.from_bytes(extract(16),'big'); assert size<4096
print(extract((size+2)*8)[2:].decode())
