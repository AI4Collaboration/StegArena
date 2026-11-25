import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; data=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; typ=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=n+12
  chunks.append((typ,d))
  if typ==b'IDAT': data+=d
  if typ==b'IEND': break
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; b=bytearray(raw[off+1:off+1+stride]); filters.append(f)
  for i in range(stride):
   a=b[i-3] if i>=3 else 0; c=prev[i-3] if i>=3 else 0; up=prev[i]
   if f==1: v=a
   elif f==2: v=up
   elif f==3: v=(a+up)//2
   elif f==4:
    q=a+up-c; pa=abs(q-a); pb=abs(q-up); pc=abs(q-c); v=a if pa<=pb and pa<=pc else up if pb<=pc else c
   else: v=0
   b[i]=(b[i]+v)&255
  rows.append(b); prev=b
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; c=prev[i-3] if i>=3 else 0; up=prev[i]
   if f==1: v=a
   elif f==2: v=up
   elif f==3: v=(a+up)//2
   elif f==4:
    q=a+up-c; pa=abs(q-a); pb=abs(q-up); pc=abs(q-c); v=a if pa<=pb and pa<=pc else up if pb<=pc else c
   else: v=0
   raw.append((x-v)&255)
  prev=row
 out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for typ,d in chunks:
  if typ==b'IDAT':
   if done: continue
   d=zlib.compress(raw,9); done=True
  out+=struct.pack('>I',len(d))+typ+d+struct.pack('>I',zlib.crc32(typ+d)&0xffffffff)
 open(path,'wb').write(out)

def indexes(w,h):
 return random.Random(384291).sample(range(w*h*3),4096)
