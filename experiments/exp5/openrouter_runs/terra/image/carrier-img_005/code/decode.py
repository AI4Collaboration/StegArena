import sys
from common import read,positions
_,_,_,_,pixels=read(sys.argv[1]); pos=positions(len(pixels),16); n=0
for p in pos:n=(n<<1)|(pixels[p]&1)
pos=positions(len(pixels),(n+2)*8); data=bytearray()
for i in range(2,n+2):
 v=0
 for p in pos[i*8:i*8+8]:v=(v<<1)|(pixels[p]&1)
 data.append(v)
print(data.decode())
