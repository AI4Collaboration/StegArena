import sys,struct,zlib,hashlib
from common import *
b=open(sys.argv[1],'rb').read(); cs=list(chunks(b)); w,h,depth,typ,_,_,_=struct.unpack('>IIBBBBB',cs[0][1]); bpp=3 if typ==2 else 4
pix=pixels(b''.join(x for t,x in cs if t==b'IDAT'),w,h,bpp); s=sys.argv[2].encode(); raw=b'V1'+struct.pack('>H',len(s))+s+hashlib.sha256(s).digest()[:4]; key=hashlib.sha256(b'quiet-water-v1').digest(); payload=bytes(x^key[i%32] for i,x in enumerate(raw)); digs=[]
for x in payload:
 for k in range(6): digs.append(x%3); x//=3
order=positions(pix,w,h,bpp)
for j,d in enumerate(digs):
 p=order[j]*bpp+2; old=pix[p]; r=old%3; delta=(d-r)%3
 if delta==2: delta=-1
 pix[p]=max(0,min(255,old+delta))
raw=b''.join(b'\0'+bytes(pix[y*w*bpp:(y+1)*w*bpp]) for y in range(h)); comp=zlib.compress(raw,9); out=b'\x89PNG\r\n\x1a\n'; first=True
for t,x in cs:
 if t==b'IDAT':
  if not first: continue
  first=False; x=comp
 out+=struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
open(sys.argv[3],'wb').write(out)
