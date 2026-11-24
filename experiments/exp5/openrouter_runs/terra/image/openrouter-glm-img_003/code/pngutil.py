import struct,zlib,random

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; ids=b''
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=12+n
  chunks.append((typ,val))
  if typ==b'IDAT': ids+=val
  if typ==b'IHDR': w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',val); assert depth==8 and color==2 and interlace==0
 raw=zlib.decompress(ids); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); off=0
 for _ in range(h):
  f=raw[off]; src=raw[off+1:off+1+stride]; off+=stride+1; row=bytearray(stride); filters.append(f)
  for i,v in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   x=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   row[i]=(v+x)&255
  rows.append(row);prev=row
 return chunks,w,h,rows,filters

def write(path,chunks,w,h,rows,filters):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   x=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
   raw.append((v-x)&255)
  prev=row
 comp=zlib.compress(raw,7)
 def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n'); emitted=False
 for t,v in chunks:
  if t==b'IDAT':
   if not emitted: out+=chunk(t,comp);emitted=True
  else:out+=chunk(t,v)
 open(path,'wb').write(out)

def positions(w,h):
 # Stable permutation of sample locations, sufficiently sparse for a short message.
 return iter(random.Random(493848374).sample(range(w*h*3),65536))
