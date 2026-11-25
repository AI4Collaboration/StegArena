import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; i=8
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; t=p[i+4:i+8]; d=p[i+8:i+8+n]; chunks.append((t,d)); i+=n+12
 h=chunks[0][1]; w,ht,depth,ctype,comp,filt,inter=struct.unpack('>IIBBBBB',h); assert (depth,ctype,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(ht):
  f=raw[y*(stride+1)]; filters.append(f); r=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   r[x]=(r[x]+v)&255
  rows.append(r); prev=r
 return chunks,w,ht,rows,filters

def write(path,chunks,w,rows,filters):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for r,f in zip(rows,filters):
  raw.append(f)
  for x in range(stride):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   raw.append((r[x]-v)&255)
  prev=r
 data=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   done=True
   for start in range(0,len(data),65536):
    d=data[start:start+65536]; out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
   continue
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(w,h):
 r=random.Random(1989231881); return r.sample(range(w*h*3),4096)
