import sys,struct,zlib,hashlib,random
from encode import decode_png,positions
w,h,bpp,pix,cs=decode_png(open(sys.argv[1],'rb').read())
ps=positions(w,h,2+256+64)
def get(n,off=0):
 out=bytearray()
 for j in range(n):
  v=0
  for k in range(8): v=(v<<1)|(pix[ps[off+j*8+k]*bpp+2]&1)
  out.append(v)
 return bytes(out)
n=struct.unpack('>H',get(2))[0]
ps=positions(w,h,(2+n+4)*8); body=get(2+n+4)
assert hashlib.sha256(body[:-4]).digest()[:4]==body[-4:]
print(body[2:-4].decode())
