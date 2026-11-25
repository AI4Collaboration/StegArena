import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); chunks=[]; p=8
 while p<len(d):
  n=int.from_bytes(d[p:p+4],'big'); t=d[p+4:p+8]; v=d[p+8:p+8+n]; chunks.append((t,v)); p+=n+12
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(v for t,v in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prior=bytearray(stride); p=0
 for y in range(h):
  f=raw[p]; p+=1; b=bytearray(raw[p:p+stride]); p+=stride; filters.append(f)
  for x in range(stride):
   a=b[x-3] if x>=3 else 0; u=prior[x]; c=prior[x-3] if x>=3 else 0
   if f==1: q=a
   elif f==2: q=u
   elif f==3: q=(a+u)//2
   elif f==4:
    v=a+u-c; pa=abs(v-a); pb=abs(v-u); pc=abs(v-c); q=a if pa<=pb and pa<=pc else (u if pb<=pc else c)
   else: q=0
   b[x]=(b[x]+q)&255
  rows.append(b); prior=b
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 stride=len(rows[0]); prior=bytearray(stride); raw=bytearray()
 for b,f in zip(rows,filters):
  raw.append(f)
  for x,v in enumerate(b):
   a=b[x-3] if x>=3 else 0; u=prior[x]; c=prior[x-3] if x>=3 else 0
   if f==1: q=a
   elif f==2: q=u
   elif f==3: q=(a+u)//2
   elif f==4:
    r=a+u-c; pa=abs(r-a); pb=abs(r-u); pc=abs(r-c); q=a if pa<=pb and pa<=pc else (u if pb<=pc else c)
   else: q=0
   raw.append((v-q)&255)
  prior=b
 compressed=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); seen=False
 for t,v in chunks:
  if t==b"caBX": continue
  if t==b'IDAT':
   if seen: continue
   v=compressed;seen=True
  out+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(383829183).sample(range(len(rows)*len(rows[0])),n)
