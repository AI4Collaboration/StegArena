import sys,struct,zlib
src,secret,dst=sys.argv[1:]
b=open(src,'rb').read(); p=8; ids=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]
 if t==b'IHDR': w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',d)
 if t==b'IDAT': ids.append(d)
 p+=n+12
assert depth==8 and ct in (2,6)
bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(ids)); stride=w*bpp
rows=[]; prev=bytearray(stride); q=0
for y in range(h):
 f=raw[q]; q+=1; cur=bytearray(raw[q:q+stride]); q+=stride
 for x in range(stride):
  a=cur[x-bpp] if x>=bpp else 0; bb=prev[x]; c=prev[x-bpp] if x>=bpp else 0
  if f==1: cur[x]=(cur[x]+a)&255
  elif f==2: cur[x]=(cur[x]+bb)&255
  elif f==3: cur[x]=(cur[x]+((a+bb)//2))&255
  elif f==4:
   pp=a+bb-c; pa=abs(pp-a); pb=abs(pp-bb); pc=abs(pp-c); pr=a if pa<=pb and pa<=pc else bb if pb<=pc else c
   cur[x]=(cur[x]+pr)&255
 rows.append(cur); prev=cur
import random,hashlib
msg=struct.pack('>H',len(secret))+secret.encode()
key=b'alpine-lake-2025'; stream=b''; counter=0
while len(stream)<len(msg):
 stream+=hashlib.sha256(key+struct.pack('>I',counter)).digest(); counter+=1
enc=bytes(a^b for a,b in zip(msg,stream))
bits=[(x>>i)&1 for x in enc for i in range(7,-1,-1)]
positions=list(range(h*stride)); random.Random(918273645).shuffle(positions)
for bit,pos in zip(bits,positions):
 y,x=divmod(pos,stride)
 if x%bpp!=3: rows[y][x]=(rows[y][x]&254)|bit
out=bytearray()
for row in rows: out.append(0); out+=row
def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,depth,ct,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(out),9))+chunk(b'IEND',b'')
open(dst,'wb').write(png)
