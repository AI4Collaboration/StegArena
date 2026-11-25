import sys
from pngutil import read,positions
_,_,pix,_,_=read(sys.argv[1]); pos=positions(len(pix)); out=bytearray()
for i in range(0,len(pos)-7,8):
 v=0
 for p in pos[i:i+8]:v=(v<<1)|(pix[p]&1)
 out.append(v)
 if len(out)>=2 and len(out)==2+int.from_bytes(out[:2],'big'):break
print(out[2:].decode())
