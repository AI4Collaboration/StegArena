import struct,zlib

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; i=8; data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; t=p[i+4:i+8]; d=p[i+8:i+8+n]; i+=12+n
  if t==b'IDAT': data+=d
  else: chunks.append((t,d))
 ih=chunks[0][1]; w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',ih); assert (depth,color,inter)==(8,2,0)
 stride=w*3; raw=zlib.decompress(data); rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  i=y*(stride+1); f=raw[i]; filters.append(f); src=raw[i+1:i+1+stride]; row=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: v=0
   elif f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[x]=(src[x]+v)&255
  rows.append(row); prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; out=bytearray(); prev=bytearray(stride)
 for y,row in enumerate(rows):
  f=filters[y]; out.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0:v=0
   elif f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out.append((row[x]-v)&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 z=zlib.compress(out,6); result=bytearray(b'\x89PNG\r\n\x1a\n')
 for t,d in chunks:
  if t==b'IEND':
   for i in range(0,len(z),65536):result+=chunk(b'IDAT',z[i:i+65536])
  result+=chunk(t,d)
 open(path,'wb').write(result)
