import sys
from pngcodec import read,positions
_,_,_,pix,_=read(sys.argv[1]);p=positions(len(pix));out=bytearray()
for i in range(0,len(p),8):
 out.append(sum((pix[p[i+j]]&1)<<(7-j) for j in range(8)))
n=int.from_bytes(out[:2],'big');print(out[2:2+n].decode())
