import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; compressed=b''
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; body=data[pos+8:pos+8+n]; pos+=n+12
  if typ==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',body); assert (depth,color,inter)==(8,2,0)
  if typ==b'IDAT': compressed+=body
  else: chunks.append((typ,body))
 raw=zlib.decompress(compressed); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); cur=bytearray(raw[off+1:off+1+stride])
  for i in range(stride):
   a=cur[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: x=a
   elif f==2: x=b
   elif f==3: x=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); x=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: x=0
   cur[i]=(cur[i]+x)&255
  rows.append(cur); prev=cur
 return w,h,rows,filters,chunks

def save(path,w,h,rows,filters,chunks):
 stride=w*3; out=bytearray(); prev=bytearray(stride)
 for cur,f in zip(rows,filters):
  out.append(f)
  for i,v in enumerate(cur):
   a=cur[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: x=a
   elif f==2: x=b
   elif f==3: x=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); x=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: x=0
   out.append((v-x)&255)
  prev=cur
 def chunk(t,b): return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b)&0xffffffff)
 result=bytearray(b'\x89PNG\r\n\x1a\n'); inserted=False
 for t,b in chunks:
  if t==b'IEND' and not inserted: result+=chunk(b'IDAT',zlib.compress(out,6)); inserted=True
  result+=chunk(t,b)
 open(path,'wb').write(result)

def positions(w,h):
 return iter(random.Random(98413012).sample(range(w*h*3), min(w*h*3, 100000)))
