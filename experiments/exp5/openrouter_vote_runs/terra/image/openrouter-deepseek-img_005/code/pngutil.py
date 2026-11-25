import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; typ=data[p+4:p+8]; v=data[p+8:p+8+n]; chunks.append((typ,v)); p+=n+12
 w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and col==2 and not inter
 raw=zlib.decompress(b''.join(v for t,v in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; src=raw[off+1:off+1+stride]; row=bytearray(stride)
  for i,x in enumerate(src):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: k=0
   elif f==1: k=a
   elif f==2: k=b
   elif f==3: k=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); k=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[i]=(x+k)&255
  rows.append(row); filters.append(f); prev=row
 return chunks,rows,filters

def save(path,chunks,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); out=bytearray()
 for row,f in zip(rows,filters):
  out.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: k=0
   elif f==1: k=a
   elif f==2: k=b
   elif f==3: k=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); k=a if pa<=pb and pa<=pc else b if pb<=pc else c
   out.append((x-k)&255)
  prev=row
 packed=zlib.compress(out,9); result=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in chunks:
  if t==b"caBX": continue
  if t==b'IDAT':
   if done: continue
   v=packed; done=True
  result+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(result)

def positions(rows):
 return random.Random(925124831).sample(range(len(rows)*len(rows[0])), 65536)
