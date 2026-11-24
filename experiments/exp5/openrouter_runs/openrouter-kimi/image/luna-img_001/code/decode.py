import sys,struct,zlib
raw=open(sys.argv[1],'rb').read(); p=8; ids=[]
while p<len(raw):
 n=struct.unpack('>I',raw[p:p+4])[0]; t=raw[p+4:p+8]; d=raw[p+8:p+8+n]
 if t==b'IHDR': w,h=struct.unpack('>II',d[:8])
 if t==b'IDAT': ids.append(d)
 p+=n+12
reds=[]
dec=zlib.decompress(b''.join(ids)); stride=w*3; prev=bytearray(stride); q=0; bits=[]
for y in range(h):
 f=dec[q]; q+=1; cur=bytearray(dec[q:q+stride]); q+=stride
 for x in range(stride):
  a=cur[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
  if f==1: cur[x]=(cur[x]+a)&255
  elif f==2: cur[x]=(cur[x]+b)&255
  elif f==3: cur[x]=(cur[x]+((a+b)//2))&255
  elif f==4:
   pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else b if pb<=pc else c
   cur[x]=(cur[x]+pr)&255
 if y==0: first=cur
 rows.append(cur) if False else None
 reds.extend(cur[::3]); prev=cur
import random
positions=list(range(w*h)); random.Random(26032026).shuffle(positions)
bits=[reds[positions[i]]&1 for i in range(1024)]
out=bytearray()
for i in range(0,len(bits),8):
 v=0
 for b in bits[i:i+8]: v=(v<<1)|b
 out.append(v)
import hashlib
key=hashlib.sha256(b'kyoto').digest(); out=bytes(v^key[i%len(key)] for i,v in enumerate(out)); print(out.split(b'\0',1)[0].decode())
