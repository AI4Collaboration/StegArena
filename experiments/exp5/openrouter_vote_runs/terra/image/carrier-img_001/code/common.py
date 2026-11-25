import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); pos=8; chunks=[]; raw=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; val=d[pos+8:pos+8+n]; pos+=n+12
  chunks.append((typ,val))
  if typ==b'IDAT': raw+=val
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 return chunks,w,h,bytearray(zlib.decompress(raw))
def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c
def transform(raw,w,h,encode=False,filters=None):
 stride=w*3; out=bytearray(len(raw)); prev=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=filters[y] if encode else raw[start]; out[start]=f; row=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   p=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   if encode: row[x]=raw[start+1+x]; out[start+1+x]=(row[x]-p)&255
   else: row[x]=(raw[start+1+x]+p)&255; out[start+1+x]=row[x]
  prev=row
 return out
def positions(w,h,n):
 rng=random.Random(23945823); return rng.sample(range(w*h*3), n)
def write(path,chunks,raw):
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in chunks:
  if t==b'IDAT':
   if not done: result+=chunk(t,zlib.compress(raw,9)); done=True
  else: result+=chunk(t,v)
 open(path,'wb').write(result)
