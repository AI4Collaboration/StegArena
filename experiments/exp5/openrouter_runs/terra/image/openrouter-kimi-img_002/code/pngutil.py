import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); p=8; chunks=[]; dat=b''
 while p<len(b):
  n=int.from_bytes(b[p:p+4],'big'); t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=n+12
  if t==b'IDAT': dat+=d
  else: chunks.append((t,d))
 ih=chunks[0][1]; w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',ih)
 assert (depth,col,inter)==(8,2,0)
 stride=w*3; raw=zlib.decompress(dat); rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); src=raw[y*(stride+1)+1:(y+1)*(stride+1)]; row=bytearray(stride)
  for i,x in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: v=0
   elif f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[i]=(x+v)&255
  rows.append(row);prev=row
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 prev=bytearray(len(rows[0])); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==0:v=0
   elif f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   else:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append((x-v)&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=b'\x89PNG\r\n\x1a\n'
 for t,d in chunks:
  if t==b'IEND':out+=chunk(b'IDAT',zlib.compress(raw,6))
  out+=chunk(t,d)
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(41718852).sample(range(len(rows)*len(rows[0])),n)
