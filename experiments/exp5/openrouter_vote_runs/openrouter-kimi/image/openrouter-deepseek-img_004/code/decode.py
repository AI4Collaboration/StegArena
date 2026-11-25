import sys,struct,zlib,hashlib
from common import *
b=open(sys.argv[1],'rb').read(); cs=list(chunks(b)); w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',cs[0][1]); bpp=3 if typ==2 else 4
pix=pixels(b''.join(x for t,x in cs if t==b'IDAT'),w,h,bpp); order=positions(pix,w,h,bpp); key=hashlib.sha256(b'quiet-water-v1').digest()
def get(n):
 out=bytearray()
 for j in range(n):
  x=0
  for k in range(6): x+=pix[order[j*6+k]*bpp+2]%3*3**k
  out.append(x^key[(j)%32])
 return bytes(out)
h=get(4); n=struct.unpack('>H',h[2:])[0]; raw=get(4+n+4); s=raw[4:4+n]; assert raw[:2]==b'V1' and hashlib.sha256(s).digest()[:4]==raw[-4:]; print(s.decode())
