import sys
from pnglib import read,positions
_,_,_,pix,_=read(sys.argv[1]); pos=positions(len(pix));
def get(n):
 return bytes(sum((pix[pos[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n))
n=int.from_bytes(get(2),'big'); print(get(n+2)[2:].decode())
