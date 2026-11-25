import sys
from encode import read,indices
_,p=read(sys.argv[1])
def extract(count):
 b=bytearray(count)
 for i,j in enumerate(indices(len(p),count*8)):b[i//8]|=(p[j]&1)<<(7-i%8)
 return b
n=int.from_bytes(extract(2),'big')
print(extract(n+2)[2:].decode())
