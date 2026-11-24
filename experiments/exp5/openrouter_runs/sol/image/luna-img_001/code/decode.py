import sys
from encode import load,positions
_,p,_,_=load(sys.argv[1]); ix=positions(len(p)); data=bytearray()
for j in range(0,len(ix),8):
    v=0
    for i in ix[j:j+8]: v=(v<<1)|(p[i]&1)
    data.append(v)
n=int.from_bytes(data[:2],'big'); print(bytes(data[2:2+n]).decode())
