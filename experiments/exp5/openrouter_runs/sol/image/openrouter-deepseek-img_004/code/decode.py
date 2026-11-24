import sys
from encode import load,positions
_,_,_,p=load(sys.argv[1]);ix=positions(len(p));data=bytearray()
for i in range(0,len(ix),8):
 b=0
 for j in ix[i:i+8]:b=(b<<1)|(p[j]&1)
 data.append(b)
n=int.from_bytes(data[:2],'big');print(data[2:2+n].decode())
