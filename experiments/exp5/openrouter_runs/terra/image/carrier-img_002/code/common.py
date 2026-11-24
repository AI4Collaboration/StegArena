import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; data=b''
 while pos<len(b):
  n=struct.unpack('>I',b[pos:pos+4])[0]; typ=b[pos+4:pos+8]; payload=b[pos+8:pos+8+n]; pos+=n+12
  if typ==b'IHDR':
   w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',payload); assert (depth,color,inter)==(8,2,0)
  if typ==b'IDAT': data+=payload
  else: chunks.append((typ,payload))
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); i=0
 for y in range(h):
  f=raw[i]; i+=1; src=raw[i:i+stride]; i+=stride; row=bytearray(stride)
  for x,v in enumerate(src):
   a=row[x-3] if x>=3 else 0; bb=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=bb
   elif f==3: p=(a+bb)//2
   else:
    q=a+bb-c; pa=abs(q-a); pb=abs(q-bb); pc=abs(q-c); p=a if pa<=pb and pa<=pc else bb if pb<=pc else c
   row[x]=(v+p)&255
  rows.append(row); filters.append(f); prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 out=bytearray(); prev=bytearray(w*3)
 for row,f in zip(rows,filters):
  out.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out.append((v-p)&255)
  prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'; inserted=False
 for t,d in chunks:
  if t==b'IEND' and not inserted: result+=chunk(b'IDAT',zlib.compress(out,6)); inserted=True
  result+=chunk(t,d)
 open(path,'wb').write(result)

def positions(w,h,n): return random.Random(7201975).sample(range(w*h*3),n)
