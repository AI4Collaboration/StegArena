#!/usr/bin/env python3
import sys,struct,zlib,hashlib
d=open(sys.argv[1],'rb').read();p=8;raw=b''
while p<len(d):
 n=struct.unpack('>I',d[p:p+4])[0];t=d[p+4:p+8];v=d[p+8:p+8+n];p+=n+12
 if t==b'IHDR':w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',v)
 if t==b'IDAT':raw+=v
nc={0:1,2:3,4:2,6:4}[ct];stride=w*nc;dat=zlib.decompress(raw);bits=[dat[y*(stride+1)]&1 for y in range(h)];v=bytearray()
for j in range((len(bits)+7)//8):
 b=0
 for k in range(8):b=(b<<1)|(bits[j*8+k] if j*8+k<len(bits) else 0)
 v.append(b)
assert v[:3]==b'SG3';n=struct.unpack('>H',v[3:5])[0];msg=bytes(v[5:5+n]);assert hashlib.sha256(msg).digest()[:4]==v[5+n:9+n];print(msg.decode())
