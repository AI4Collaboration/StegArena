import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; i=8; chunks=[]; data=b''
 while i<len(b):
  n=struct.unpack('>I',b[i:i+4])[0]; t=b[i+4:i+8]; d=b[i+8:i+8+n]; i+=12+n
  if t==b'IDAT': data+=d
  else: chunks.append((t,d))
  if t==b'IEND': break
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prior=bytearray(stride); pos=0
 for y in range(h):
  f=raw[pos]; src=raw[pos+1:pos+1+stride]; pos+=stride+1; out=bytearray(stride)
  for x,v in enumerate(src):
   a=out[x-3] if x>=3 else 0; b=prior[x]; c=prior[x-3] if x>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out[x]=(v+p)&255
  rows.append(out); filters.append(f); prior=out
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prior=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prior[x]; c=prior[x-3] if x>=3 else 0
   if f==0: p=0
   elif f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   else:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append((v-p)&255)
  prior=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 with open(path,'wb') as out:
  out.write(b'\x89PNG\r\n\x1a\n')
  for t,d in chunks:
   if t==b'IEND': out.write(chunk(b'IDAT',zlib.compress(raw,9)))
   out.write(chunk(t,d))

def positions(w,h): return iter(random.Random(188324823).sample(range(w*h*3),w*h*3))
