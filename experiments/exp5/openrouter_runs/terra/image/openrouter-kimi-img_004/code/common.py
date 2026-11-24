import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); pos=8; ids=[]; chunks=[]
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IHDR':
   w,h,depth,ct,_,_,inter=struct.unpack('>IIBBBBB',val)
   if (depth,ct,inter)!=(8,2,0): raise ValueError('expected noninterlaced 8-bit RGB')
  if typ==b'IDAT': ids.append(val)
  else: chunks.append((typ,val))
 raw=zlib.decompress(b''.join(ids)); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride); p=0
 for y in range(h):
  ft=raw[p]; p+=1; row=bytearray(raw[p:p+stride]);p+=stride
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if ft==1: v=a
   elif ft==2: v=b
   elif ft==3: v=(a+b)//2
   elif ft==4:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else: v=0
   row[i]=(row[i]+v)&255
  filters.append(ft); rows.append(row); prev=row
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for row,ft in zip(rows,filters):
  raw.append(ft); out=bytearray(stride)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if ft==1: v=a
   elif ft==2: v=b
   elif ft==3: v=(a+b)//2
   elif ft==4:
    q=a+b-c; da=abs(q-a); db=abs(q-b); dc=abs(q-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else: v=0
   out[i]=(row[i]-v)&255
  raw.extend(out); prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(raw,6); output=bytearray(b'\x89PNG\r\n\x1a\n')
 for t,d in chunks:
  if t==b'IEND':
   for i in range(0,len(compressed),65536):output+=chunk(b'IDAT',compressed[i:i+65536])
  output+=chunk(t,d)
 open(path,'wb').write(output)

def positions(w,h,n):
 return random.Random(89491341).sample(range(w*h*3),n)
