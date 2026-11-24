import sys
from encode import load,positions
_,_,_,pix,_=load(sys.argv[1]); pos=positions(len(pix)); data=bytearray()
for k in range(0,len(pos),8):
 v=0
 for i in pos[k:k+8]: v=(v<<1)|(pix[i]&1)
 data.append(v)
 if len(data)>=2 and len(data)==2+int.from_bytes(data[:2],'big'): break
print(data[2:].decode())
