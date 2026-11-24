import sys,hashlib
from pngutil import load,positions
w,h,rows,chunks=load(sys.argv[1]); indexes=positions(w,h,16)
def bits(ix):
 b=bytearray((len(ix)+7)//8)
 for k,i in enumerate(ix):
  y,x=divmod(i,w*3); b[k//8]|=(rows[y][x]&1)<<(7-k%8)
 return b
n=int.from_bytes(bits(indexes),'big'); payload=bits(positions(w,h,(n+2)*8))[2:]; mask=hashlib.shake_256(b'coastal-light-1927').digest(n); print(bytes(a^b for a,b in zip(payload,mask)).decode())
