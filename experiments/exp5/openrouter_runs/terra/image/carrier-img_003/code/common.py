import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; i=8
 while i<len(p):
  n=int.from_bytes(p[i:i+4],'big'); t=p[i+4:i+8]; d=p[i+8:i+8+n]; chunks.append((t,d)); i+=12+n
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; x=raw[y*(stride+1)+1:(y+1)*(stride+1)]; row=bytearray(stride)
  for i,v in enumerate(x):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0: q=0
   elif f==1: q=a
   elif f==2: q=b
   elif f==3: q=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   row[i]=(v+q)&255
  rows.append(row); filters.append(f); prev=row
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 raw=bytearray(); prev=bytearray(len(rows[0]))
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==0:q=0
   elif f==1:q=a
   elif f==2:q=b
   elif f==3:q=(a+b)//2
   else:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   raw.append((v-q)&255)
  prev=row
 data=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   d=data; done=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(197245013).sample(range(len(rows)*len(rows[0])),n)
