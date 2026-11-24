import sys,hashlib
from pngutil import read,positions
_,_,_,_,pix=read(sys.argv[1]);ps=positions(len(pix));data=bytearray()
for i in range(0,len(ps),8):
 b=0
 for p in ps[i:i+8]:b=(b<<1)|(pix[p]&1)
 data.append(b ^ hashlib.shake_256(b'dune-light-v2').digest(len(data)+1)[-1])
 if len(data)>=2 and len(data)==int.from_bytes(data[:2],'big')+2:break
print(data[2:].decode())
