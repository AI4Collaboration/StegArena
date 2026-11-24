import sys,struct,zlib
b=open(sys.argv[1],'rb').read(); p=8; ids=[]
while p<len(b):
 n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]
 if t==b'IHDR': w,h,depth,ct,_,_,_=struct.unpack('>IIBBBBB',d)
 if t==b'IDAT': ids.append(d)
 p+=n+12
bpp=3 if ct==2 else 4; raw=zlib.decompress(b''.join(ids)); stride=w*bpp; prev=bytearray(stride); q=0; values=[]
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
 prev=cur
import random,hashlib
positions=list(range(h*stride)); random.Random(918273645).shuffle(positions)
bits=[]
for pos in positions:
 y,x=divmod(pos,stride)
 if x%bpp!=3: bits.append(values[pos] if False else 0)
# Reconstruct selected bytes directly from the unfiltered raster.
raster=b''.join(bytes(r) for r in [])
# Store rows during a second lightweight unfiltering pass.
prev=bytearray(stride); q=0; allrows=[]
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
 allrows.append(cur); prev=cur
bits=[]
for pos in positions:
 y,x=divmod(pos,stride)
 if x%bpp!=3: bits.append(allrows[y][x]&1)
def getbyte(i):
 v=0
 for z in bits[i*8:i*8+8]: v=(v<<1)|z
 return v
key=b'alpine-lake-2025'; stream=b''; counter=0
while len(stream)<4096:
 stream+=hashlib.sha256(key+struct.pack('>I',counter)).digest(); counter+=1
length=((getbyte(0)^stream[0])<<8) | (getbyte(1)^stream[1])
out=bytes(getbyte(i+2)^stream[i+2] for i in range(length))
print(out.decode())
