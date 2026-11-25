import sys, struct, hashlib
from encode import read_png,positions
_,_,_,pixels,_=read_png(sys.argv[1]); indices=positions(len(pixels),16)
def getbytes(indices):
 return bytes(sum((pixels[indices[j+k]]&1)<<(7-k) for k in range(8)) for j in range(0,len(indices),8))
n=struct.unpack('>H',getbytes(indices))[0]; data=getbytes(positions(len(pixels),(n+2)*8))[2:]; key=hashlib.shake_256(b'image detail').digest(n); print(bytes(a^b for a,b in zip(data,key)).decode())
