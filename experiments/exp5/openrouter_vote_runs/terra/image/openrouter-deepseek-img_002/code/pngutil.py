import struct,zlib

def load(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]; ids=b''
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; d=data[p+8:p+8+n]; p+=n+12
  chunks.append((t,d))
  if t==b'IDAT': ids+=d
  if t==b'IEND':break
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2 and not inter
 raw=zlib.decompress(ids); stride=w*3; rows=[]; prev=bytearray(stride); pos=0
 for y in range(h):
  f=raw[pos]; row=bytearray(raw[pos+1:pos+1+stride]); pos+=stride+1
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[i]=(row[i]+v)&255
  rows.append(row); prev=row
 return w,h,chunks,rows

def save(path,w,h,chunks,rows):
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 # adaptive filters for standard compression
 raw=bytearray(); prev=bytearray(w*3)
 for row in rows:
  choices=[]
  for f in range(5):
   out=bytearray(len(row))
   for i,x in enumerate(row):
    a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
    if f==0:v=0
    elif f==1:v=a
    elif f==2:v=b
    elif f==3:v=(a+b)//2
    else:
     q=a+b-c; pa=abs(q-a); pb=abs(q-b); pc=abs(q-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
    out[i]=(x-v)&255
   choices.append((sum(min(x,256-x) for x in out),f,out))
  _,f,out=min(choices,key=lambda x:x[0]); raw.append(f); raw.extend(out); prev=row
 out=b'\x89PNG\r\n\x1a\n'; done=False
 for t,d in chunks:
  if t==b'IDAT':
   if not done: out+=chunk(b'IDAT',zlib.compress(raw,9)); done=True
  else: out+=chunk(t,d)
 open(path,'wb').write(out)
