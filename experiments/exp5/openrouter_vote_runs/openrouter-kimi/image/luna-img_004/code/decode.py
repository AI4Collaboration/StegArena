#!/usr/bin/env python3
import sys,struct,zlib,hashlib
raw=open(sys.argv[1],'rb').read(); p=8; ids=[]
while p<len(raw):
 n=struct.unpack('>I',raw[p:p+4])[0]; t=raw[p+4:p+8]; d=raw[p+8:p+8+n]; p+=n+12
 if t==b'IHDR': ih=d
 elif t==b'IDAT': ids.append(d)
w,h,depth,ctype,_,_,_=struct.unpack('>IIBBBBB',ih); bpp=3 if ctype==2 else 4; stride=w*bpp
dat=zlib.decompress(b''.join(ids)); filters=[dat[y*(stride+1)] for y in range(h)]
def get(n): return bytes(sum((1-(filters[k*8+i]&1))<<(7-i) for i in range(8)) for k in range(n))
head=get(13)
if head[:3]!=b'ST2': raise ValueError('no message')
n=struct.unpack('>H',head[3:5])[0]; body=get(13+n); secret=body[13:]
if hashlib.sha256(secret).digest()[:8]!=body[5:13]: raise ValueError('corrupt')
print(secret.decode())
