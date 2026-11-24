import struct,zlib

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; i=8; data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; t=p[i+4:i+8]; d=p[i+8:i+8+n]; i+=n+12
  chunks.append((t,d))
  if t==b'IDAT': data+=d
  if t==b'IHDR':
   w,h,depth,ct,comp,filt,inter=struct.unpack('>IIBBBBB',d); assert (depth,ct,inter)==(8,2,0)
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=raw[start]; filters.append(f); r=bytearray(raw[start+1:start+1+stride])
  for x in range(stride):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p0=a+b-c; pa=abs(p0-a); pb=abs(p0-b); pc=abs(p0-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   r[x]=(r[x]+v)&255
  rows.append(r); prev=r
 return w,h,chunks,rows,filters

def write(path,w,h,chunks,rows,filters):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for r,f in zip(rows,filters):
  raw.append(f); out=bytearray(stride)
  for x in range(stride):
   a=r[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p0=a+b-c; pa=abs(p0-a); pb=abs(p0-b); pc=abs(p0-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   out[x]=(r[x]-v)&255
  raw.extend(out); prev=r
 data=zlib.compress(raw,9); output=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   d=data; done=True
  output+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(output)
