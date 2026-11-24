import sys,struct,zlib
src,secret,out=sys.argv[1:]; raw=open(src,'rb').read(); p=8; ids=[]; chunks=[]
while p<len(raw):
 n=struct.unpack('>I',raw[p:p+4])[0]; t=raw[p+4:p+8]; d=raw[p+8:p+8+n]; chunks.append((t,d))
 if t==b'IDAT': ids.append(d)
 p+=n+12
w,h=struct.unpack('>II',chunks[0][1][:8]); dec=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; prev=bytearray(stride); q=0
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
 rows.append(cur); prev=cur
import hashlib
plain=secret.encode()+b'\0'; key=hashlib.sha256(b'kyoto').digest(); cipher=bytes(v^key[i%len(key)] for i,v in enumerate(plain))
bits=[]
for v in cipher: bits += [(v>>i)&1 for i in range(7,-1,-1)]
import random
positions=list(range(w*h)); random.Random(26032026).shuffle(positions)
for i,v in enumerate(bits):
 y,x=divmod(positions[i],w); rows[y][x*3]=(rows[y][x*3]&254)|v
for y in range(h):
 for x in range(w):
  if (y*w+x) not in set(positions[:len(bits)]): rows[y][x*3]^=random.Random(y*w+x).randrange(2)
enc=b''.join(b'\0'+bytes(r) for r in rows); comp=zlib.compress(enc,9)
outchunks=[]
for t,d in chunks:
 if t==b'IDAT':
  if not any(x[0]==b'IDAT' for x in outchunks): outchunks.append((b'IDAT',comp))
 else: outchunks.append((t,d))
with open(out,'wb') as f:
 f.write(b'\x89PNG\r\n\x1a\n')
 for t,d in outchunks: f.write(struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff))
