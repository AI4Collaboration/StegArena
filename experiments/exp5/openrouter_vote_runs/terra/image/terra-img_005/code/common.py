import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; i=8; chunks=[]; ids=b''
 while i<len(p):
  n=int.from_bytes(p[i:i+4],'big'); t=p[i+4:i+8]; d=p[i+8:i+8+n]; i+=n+12
  chunks.append((t,d))
  if t==b'IDAT': ids+=d
 w,h,depth,color,comp,flt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(ids); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; src=raw[y*(stride+1)+1:(y+1)*(stride+1)]; row=bytearray(stride); filters.append(f)
  for x,v in enumerate(src):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    p0=a+b-c; pa=abs(p0-a); pb=abs(p0-b); pc=abs(p0-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[x]=(v+pred)&255
  rows.append(row);prev=row
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==0: pred=0
   elif f==1: pred=a
   elif f==2: pred=b
   elif f==3: pred=(a+b)//2
   else:
    p0=a+b-c; pa=abs(p0-a); pb=abs(p0-b); pc=abs(p0-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append((v-pred)&255)
  prev=row
 data=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for t,d in chunks:
  if t==b'IDAT':
   if written: continue
   d=data; written=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(7103901).sample(range(len(rows)*len(rows[0])),n)

def filter_order(row,prev):
 scores=[0]*5
 for x,v in enumerate(row):
  a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
  p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); q=a if pa<=pb and pa<=pc else b if pb<=pc else c
  for i,pred in enumerate((0,a,b,(a+b)//2,q)):
   d=(v-pred)&255; scores[i]+=min(d,256-d)
 return sorted(range(5),key=lambda i:(scores[i],i))
