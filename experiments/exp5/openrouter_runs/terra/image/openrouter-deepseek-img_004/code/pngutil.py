import struct,zlib,random

def chunks(data):
 p=8
 while p<len(data):
  n=struct.unpack('>I',data[p:p+4])[0]; t=data[p+4:p+8]; v=data[p+8:p+8+n]; p+=n+12
  yield t,v
  if t==b'IEND': break

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 cs=list(chunks(open(path,'rb').read())); w,h,depth,ct,cm,fm,inter=struct.unpack('>IIBBBBB',cs[0][1]); assert (depth,ct,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(v for t,v in cs if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; filters.append(f); row=bytearray(raw[pos+1:pos+1+stride])
  if f:
   for x in range(stride):
    a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
    row[x]=(row[x]+(a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
  rows.append(row); prev=row
 return cs,rows,filters

def write(path,cs,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  if f==0: raw.extend(row)
  else:
   out=bytearray(stride)
   for x in range(stride):
    a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
    out[x]=(row[x]-(a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
   raw.extend(out)
  prev=row
 def pack(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in cs:
  if t==b"caBX": continue
  if t==b'IDAT':
   if not done: out.extend(pack(t,zlib.compress(raw,9))); done=True
  else: out.extend(pack(t,v))
 open(path,'wb').write(out)

def positions(rows,n):
 return random.Random(812357142).sample(range(len(rows)*len(rows[0])),n)
