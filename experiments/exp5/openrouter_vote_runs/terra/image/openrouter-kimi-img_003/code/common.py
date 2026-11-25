import struct,zlib,random

def load(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]; data=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; typ=b[p+4:p+8]; val=b[p+8:p+8+n]; p+=n+12
  if typ==b'IDAT': data+=val
  else: chunks.append((typ,val))
  if typ==b'IEND': break
 ih=chunks[0][1]; w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ih); assert (depth,color,inter)==(8,2,0)
 stride=w*3; raw=zlib.decompress(data); pixels=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  i=y*(stride+1); f=raw[i]; filters.append(f); row=bytearray(raw[i+1:i+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: pred=0
   row[x]=(row[x]+pred)&255
  pixels.extend(row); prev=row
 return w,h,chunks,filters,pixels

def save(path,w,h,chunks,filters,pixels):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for y in range(h):
  f=filters[y]; row=pixels[y*stride:(y+1)*stride]; raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: pred=0
   raw.append((v-pred)&255)
  prev=row
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n'); inserted=False
 for t,v in chunks:
  if t==b'IEND' and not inserted: out+=chunk(b'IDAT',zlib.compress(raw,9)); inserted=True
  out+=chunk(t,v)
 open(path,'wb').write(out)

def positions(n,k): return random.Random(73481361).sample(range(n),k)
