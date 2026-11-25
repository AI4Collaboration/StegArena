import zlib,struct

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 data=open(path,'rb').read(); pos=8; chunks=[]; packed=[]
 while pos<len(data):
  n=int.from_bytes(data[pos:pos+4],'big'); t=data[pos+4:pos+8]; d=data[pos+8:pos+8+n];pos+=n+12
  chunks.append((t,d))
  if t==b'IDAT':packed.append(d)
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(packed)); stride=3*w; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; q=raw[off+1:off+1+stride]; row=bytearray(stride)
  if f==0: row[:]=q
  elif f==1:
   for i in range(stride): row[i]=(q[i]+(row[i-3] if i>=3 else 0))&255
  elif f==2:
   for i in range(stride): row[i]=(q[i]+prev[i])&255
  elif f==3:
   for i in range(stride): row[i]=(q[i]+((row[i-3] if i>=3 else 0)+prev[i])//2)&255
  elif f==4:
   for i in range(stride): row[i]=(q[i]+paeth(row[i-3] if i>=3 else 0,prev[i],prev[i-3] if i>=3 else 0))&255
  rows.append(row);filters.append(f);prev=row
 return chunks,rows,filters,raw

def write(path,chunks,rows,filters,original,changed):
 stride=len(rows[0]); raw=bytearray(original); prev=bytearray(stride)
 for y,row in enumerate(rows):
  if y in changed or y-1 in changed:
   f=filters[y]; off=y*(stride+1)+1
   for i,v in enumerate(row):
    a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
    pred=0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)
    raw[off+i]=(v-pred)&255
  prev=row
 compressed=zlib.compress(raw,6)
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for t,d in chunks:
  if t==b'IDAT':
   if not written:
    for i in range(0,len(compressed),65536):out+=chunk(b'IDAT',compressed[i:i+65536])
    written=True
  else:out+=chunk(t,d)
 open(path,'wb').write(out)
