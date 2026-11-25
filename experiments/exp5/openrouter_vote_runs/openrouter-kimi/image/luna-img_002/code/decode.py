#!/usr/bin/env python3
import sys,struct,zlib,random
b=open(sys.argv[1],'rb').read(); p=8; ids=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=n+12
 if t==b'IHDR': w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',d)
 if t==b'IDAT': ids.append(d)
raw=zlib.decompress(b''.join(ids)); stride=w*3; pixels=bytearray(); prev=bytearray(stride); p=0
for y in range(h):
 ft=raw[p];p+=1;scan=bytearray(raw[p:p+stride]);p+=stride
 for x in range(stride):
  a=scan[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
  if ft==1:scan[x]=(scan[x]+a)&255
  elif ft==2:scan[x]=(scan[x]+bb)&255
  elif ft==3:scan[x]=(scan[x]+((a+bb)//2))&255
  elif ft==4:
   q=a+bb-c;pa=abs(q-a);pb=abs(q-bb);pc=abs(q-c)
   scan[x]=(scan[x]+(a if pa<=pb and pa<=pc else bb if pb<=pc else c))&255
 pixels+=scan;prev=scan
rng=random.Random(0x51A7E); pos=rng.sample(range(len(pixels)),4096)
n=int(''.join(str(pixels[x]&1) for x in pos[:32]),2)
pos=pos[32:32+8*n]
msg=bytes(int(''.join(str(pixels[x]&1) for x in pos[i:i+8]),2) for i in range(0,8*n,8))
print(msg.decode())
