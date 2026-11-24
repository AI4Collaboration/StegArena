import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; i=8; chunks=[]; data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; t=p[i+4:i+8]; v=p[i+8:i+8+n]; i+=n+12
  if t==b'IDAT': data+=v
  else: chunks.append((t,v))
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(data); stride=w*3; rows=[]; prev=bytearray(stride); fs=[]
 for y in range(h):
  start=y*(stride+1); f=raw[start]; fs.append(f); src=raw[start+1:start+1+stride]; out=bytearray(stride)
  for x,v in enumerate(src):
   a=out[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v+=a
   elif f==2: v+=b
   elif f==3: v+=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); v+=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out[x]=v&255
  rows.append(out); prev=out
 return w,h,chunks,rows,fs

def write(path,w,h,chunks,rows,fs):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,fs):
  raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v-=a
   elif f==2: v-=b
   elif f==3: v-=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); v-=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append(v&255)
  prev=row
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 with open(path,'wb') as o:
  o.write(b'\x89PNG\r\n\x1a\n')
  for t,v in chunks:
   if t==b'caBX': continue
   if t==b'IEND': o.write(chunk(b'IDAT',zlib.compress(raw,9)))
   o.write(chunk(t,v))

def positions(w,h,n): return random.Random(8197319224).sample(range(w*h*3),n)
