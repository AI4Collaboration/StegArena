import sys,struct
from common import read,positions
w,h,pix,_,_=read(sys.argv[1]); p=positions(len(pix))
def get(n):
 return bytes(sum((pix[p[i*8+j]]&1)<<(7-j) for j in range(8)) for i in range(n))
n=struct.unpack('>I',get(4))[0]; print(get(4+n)[4:].decode())
