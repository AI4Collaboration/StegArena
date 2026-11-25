import struct,zlib,random

filters=[]
def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]; data=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; typ=b[p+4:p+8]; v=b[p+8:p+8+n]; p+=12+n
  if typ==b'IHDR':
   w,h,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',v); assert (depth,col,inter)==(8,2,0)
  if typ==b'IDAT': data+=v
  else: chunks.append((typ,v))
 raw=zlib.decompress(data); stride=w*3; out=bytearray(stride*h); prev=bytearray(stride); pos=0
 for y in range(h):
  f=raw[pos]; filters.append(f); pos+=1; row=bytearray(raw[pos:pos+stride]); pos+=stride
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[x]=(row[x]+v)&255
  out[y*stride:(y+1)*stride]=row; prev=row
 return w,h,out,chunks

def write(path,w,h,pixels,chunks):
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 # Use adaptive PNG filtering for natural compression.
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]; f=filters[y]; v=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: q=0
   elif f==1: q=a
   elif f==2: q=b
   elif f==3: q=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   v[x]=(row[x]-q)&255
  raw.append(f); raw.extend(v); prev=row
 compressor=zlib.compressobj(6,zlevel:=zlib.DEFLATED,15,9,zlib.Z_FILTERED)
 compressed=compressor.compress(raw)+compressor.flush()
 result=bytearray(b'\x89PNG\r\n\x1a\n'); inserted=False
 for t,v in chunks:
  if t==b'IEND' and not inserted: result+=b''.join(chunk(b'IDAT',compressed[i:i+65536]) for i in range(0,len(compressed),65536)); inserted=True
  result+=chunk(t,v)
 open(path,'wb').write(result)

def positions(n,count): return random.Random(1237859123).sample(range(n),count)
