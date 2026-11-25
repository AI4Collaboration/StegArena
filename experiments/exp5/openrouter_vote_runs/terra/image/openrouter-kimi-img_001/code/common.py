import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; packed=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; pos+=12+n
  if t==b'IHDR': w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',v); assert (depth,color,inter)==(8,2,0)
  if t==b'IDAT': packed+=v
  chunks.append((t,v))
 raw=zlib.decompress(packed); stride=w*3; filters=[raw[y*(stride+1)] for y in range(h)]; rows=[]; prev=bytearray(stride); pos=0
 for y in range(h):
  f=raw[pos]; pos+=1; row=bytearray(raw[pos:pos+stride]);pos+=stride
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: p=0
   row[i]=(row[i]+p)&255
  rows.append(row);prev=row
 return w,h,(chunks,filters),rows

def write(path,w,h,info,rows):
 chunks,filters=info
 raw=bytearray();prev=bytearray(w*3)
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: p=a
   elif f==2: p=b
   elif f==3: p=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: p=0
   raw.append((v-p)&255)
  prev=row
 compressor=zlib.compressobj(6,zlib.DEFLATED,15,9,zlib.Z_FILTERED); packed=compressor.compress(raw)+compressor.flush(); out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 def chunk(t,v):
  return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 for t,v in chunks:
  if t==b'IDAT':
   if done: continue
   for i in range(0,len(packed),65536): out+=chunk(t,packed[i:i+65536])
   done=True;continue
  out+=chunk(t,v)
 open(path,'wb').write(out)

def positions(w,h,n):
 return random.Random(19871877).sample(range(w*h*3),n)
