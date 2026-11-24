import struct,zlib

def read(path):
 data=open(path,'rb').read(); pos=8; chunks=[]; ids=[]
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0];typ=data[pos+4:pos+8];d=data[pos+8:pos+8+n];pos+=n+12
  chunks.append((typ,d))
  if typ==b'IDAT': ids.append(d)
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]);assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(ids));stride=w*3;rows=[];filters=[]; prev=bytearray(stride);p=0
 for y in range(h):
  f=raw[p]; r=bytearray(raw[p+1:p+1+stride]);p+=stride+1;filters.append(f)
  for x in range(stride):
   a=r[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   r[x]=(r[x]+v)&255
  rows.append(r);prev=r
 return chunks,w,h,rows,filters

def write(path,chunks,w,h,rows,filters):
 stride=w*3; prev=bytearray(stride);out=bytearray()
 for row,f in zip(rows,filters):
  out.append(f);r=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   r[x]=(row[x]-v)&255
  out.extend(r);prev=row
 compressed=zlib.compress(out,9);out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for typ,d in chunks:
  if typ==b'IDAT':
   if done:continue
   d=compressed;done=True
  out+=struct.pack('>I',len(d))+typ+d+struct.pack('>I',zlib.crc32(typ+d)&0xffffffff)
 open(path,'wb').write(out)
