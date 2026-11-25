import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; dat=[]
 assert p[:8]==b'\x89PNG\r\n\x1a\n'
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; typ=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IHDR':
   w,h,depth,color,comp,filt,interlace=struct.unpack('>IIBBBBB',d); assert (depth,color,interlace)==(8,2,0)
  if typ==b'IDAT': dat.append(d)
  else: chunks.append((typ,d))
 raw=zlib.decompress(b''.join(dat)); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 def paeth(a,b,c):
  p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); src=raw[y*(stride+1)+1:(y+1)*(stride+1)]; row=bytearray(stride)
  for i,x in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; row[i]=(x+v)&255
  rows.append(row);prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; raw=bytearray();prev=bytearray(stride)
 def paeth(a,b,c):
  p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; raw.append((x-v)&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n')
 for t,d in chunks:
  if t==b'IEND':
   for i in range(0,len(compressed),65536):out.extend(chunk(b'IDAT',compressed[i:i+65536]))
  out.extend(chunk(t,d))
 open(path,'wb').write(out)

def positions(w,h):
 a=list(range(w*h*3)); random.Random(987654321).shuffle(a);return a
