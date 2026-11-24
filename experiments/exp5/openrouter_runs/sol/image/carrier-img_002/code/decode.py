import sys
from encode import read,positions
_,_,_,_,pix=read(sys.argv[1])
p=positions(len(pix),32)
def unpack(ps):
 out=bytearray(len(ps)//8)
 for i,pos in enumerate(ps):out[i//8]|=(pix[pos]&1)<<(7-i%8)
 return bytes(out)
n=int.from_bytes(unpack(p),'big')
assert n<100000
print(unpack(positions(len(pix),(n+4)*8))[4:].decode())
