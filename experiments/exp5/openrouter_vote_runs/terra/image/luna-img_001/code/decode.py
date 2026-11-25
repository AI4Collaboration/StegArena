import sys
from common import load,positions
w,h,rows,_,_=load(sys.argv[1]); pos=positions(w,h,16)
def bits(pos):
 data=bytearray((len(pos)+7)//8)
 for j,p in enumerate(pos):
  y,x=divmod(p,w*3);data[j//8]|=(rows[y][x]&1)<<(7-j%8)
 return data
n=int.from_bytes(bits(pos),'big');print(bits(positions(w,h,16+n*8))[2:].decode())
