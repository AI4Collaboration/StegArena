import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; dat=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n];pos+=12+n
  if t==b'IHDR': w,h,depth,typ,comp,filt,inter=struct.unpack('>IIBBBBB',d); assert (depth,typ,inter)==(8,2,0)
  if t==b'IDAT': dat+=d
  else: chunks.append((t,d))
 raw=zlib.decompress(dat); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); offset=0
 for y in range(h):
  f=raw[offset]; r=bytearray(raw[offset+1:offset+1+stride]); offset+=stride+1; filters.append(f)
  for i in range(stride):
   a=r[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   r[i]=(r[i]+v)&255
  rows.append(r);prev=r
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; raw=bytearray();prev=bytearray(stride)
 for r,f in zip(rows,filters):
  raw.append(f)
  for i in range(stride):
   a=r[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   raw.append((r[i]-v)&255)
  prev=r
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=b'\x89PNG\r\n\x1a\n'
 for t,d in chunks:
  if t==b'IEND':out+=chunk(b'IDAT',zlib.compress(raw,9))
  out+=chunk(t,d)
 open(path,'wb').write(out)

def positions(w,h,n):return random.Random(7319291).sample(range(w*h*3),n)
