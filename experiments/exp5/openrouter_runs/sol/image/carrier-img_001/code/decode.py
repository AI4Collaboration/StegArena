import sys,struct,hashlib
from encode import read,positions
_,pix,_,_=read(sys.argv[1])
def extract(n):
 b=bytearray(n)
 for j,p in enumerate(positions(len(pix),n*8)):b[j//8]|=(pix[p]&1)<<(7-j%8)
 mask=hashlib.shake_256(b'landscape-v1').digest(n)
 return bytes(a^c for a,c in zip(b,mask))
length=struct.unpack('>H',extract(2))[0]
print(extract(length+2)[2:].decode())
