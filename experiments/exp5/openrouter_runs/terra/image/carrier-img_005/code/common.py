import struct,zlib,random

def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; compressed=b''
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n];pos+=n+12
  chunks.append((typ,val))
  if typ==b'IDAT':compressed+=val
 w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,interlace)==(8,2,0)
 stride=w*3; raw=zlib.decompress(compressed); pixels=bytearray();filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); row=bytearray(raw[off+1:off+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   v=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   row[x]=(row[x]+v)&255
  pixels.extend(row);prev=row
 return chunks,w,h,filters,pixels

def write(path,chunks,w,h,filters,pixels):
 stride=w*3; prev=bytearray(stride);out=bytearray()
 for y,f in enumerate(filters):
  row=pixels[y*stride:(y+1)*stride]; out.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   v=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   out.append((row[x]-v)&255)
  prev=row
 packed=zlib.compress(out,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for typ,val in chunks:
  if typ==b'IDAT':
   if done:continue
   val=packed;done=True
  result.extend(struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff))
 open(path,'wb').write(result)

def positions(n,k):return random.Random(76812234).sample(range(n),k)
