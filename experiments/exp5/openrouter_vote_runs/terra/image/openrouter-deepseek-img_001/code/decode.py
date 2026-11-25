import sys
from pngutil import read,positions
_,rows,_=read(sys.argv[1]); w=len(rows[0]); pos=positions(rows,16)
def get(ps):
 bits=[rows[p//w][p%w]&1 for p in ps]; return bytes(sum(bits[i+j]<<(7-j) for j in range(8)) for i in range(0,len(bits),8))
n=int.from_bytes(get(pos),'big'); allpos=positions(rows,(n+2)*8); print(get(allpos)[2:].decode())
