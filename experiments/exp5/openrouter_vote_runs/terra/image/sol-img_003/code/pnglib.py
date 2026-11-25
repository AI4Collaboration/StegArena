import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; data=b''
 while pos<len(p):
  n=int.from_bytes(p[pos:pos+4],'big'); t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=12+n
  if t==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',d); assert (depth,color,inter)==(8,2,0)
  if t==b'IDAT': data+=d
  else: chunks.append((t,d))
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 def paeth(a,b,c):
  p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c)
  return a if x<=y and x<=z else b if y<=z else c
 for y in range(h):
  off=y*(stride+1); f=raw[off]; line=bytearray(raw[off+1:off+1+stride]); filters.append(f)
  for i in range(stride):
   a=line[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f];line[i]=(line[i]+v)&255
  rows.append(line);prev=line
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 def paeth(a,b,c):
  p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c)
  return a if x<=y and x<=z else b if y<=z else c
 for line,f in zip(rows,filters):
  out.append(f)
  for i,v in enumerate(line):
   a=line[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   out.append((v-(0,a,b,(a+b)//2,paeth(a,b,c))[f])&255)
  prev=line
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 with open(path,'wb') as fp:
  fp.write(b'\x89PNG\r\n\x1a\n')
  for t,d in chunks:
   if t==b'IEND': fp.write(chunk(b'IDAT',zlib.compress(out,6)))
   fp.write(chunk(t,d))

def positions(w,h,n): return random.Random(7348234902).sample(range(w*h*3),n)
