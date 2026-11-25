import struct,zlib,random

def load(path):
 b=open(path,'rb').read(); pos=8; chunks=[]; ids=b''
 while pos<len(b):
  n=struct.unpack('>I',b[pos:pos+4])[0]; typ=b[pos+4:pos+8]; data=b[pos+8:pos+8+n];pos+=12+n
  if typ==b'IDAT': ids+=data
  else: chunks.append((typ,data))
  if typ==b'IEND': break
 w,h,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,col,inter)==(8,2,0)
 raw=zlib.decompress(ids); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); row=bytearray(raw[off+1:off+1+stride])
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[i]=(row[i]+v)&255
  rows.append(row);prev=row
 return w,h,rows,filters,chunks

def save(path,w,h,rows,filters,chunks):
 raw=bytearray();prev=bytearray(w*3)
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   raw.append((x-v)&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for t,d in chunks:
  if t==b'IEND' and not done:out+=chunk(b'IDAT',zlib.compress(raw,6));done=True
  out+=chunk(t,d)
 open(path,'wb').write(out)

def positions(w,h,n): return random.Random(78129507).sample(range(w*h*3),n)
