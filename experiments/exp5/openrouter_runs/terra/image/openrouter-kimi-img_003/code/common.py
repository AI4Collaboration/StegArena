import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; i=8; chunks=[]; data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; typ=p[i+4:i+8]; val=p[i+8:i+8+n]; i+=n+12
  if typ==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',val); assert (depth,color,inter)==(8,2,0)
  if typ==b'IDAT': data+=val
  else: chunks.append((typ,val))
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); row=bytearray(raw[off+1:off+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   else: v=0
   row[x]=(row[x]+v)&255
  rows.append(row); prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 for row,f in zip(rows,filters):
  out.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   else: v=0
   out.append((row[x]-v)&255)
  prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(bytes(out),6)
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n')
  for typ,val in chunks:
   if typ==b'IEND':
    for i in range(0,len(compressed),65536): f.write(chunk(b'IDAT',compressed[i:i+65536]))
   f.write(chunk(typ,val))

def positions(w,h,n): return random.Random(984167321).sample(range(w*h*3),n)
