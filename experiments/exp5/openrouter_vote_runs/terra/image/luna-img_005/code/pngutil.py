import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; p=8; chunks=[]
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; chunks.append((t,d)); p+=n+12
 h=chunks[0][1]; w,ht,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',h); assert (depth,col,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(ht):
  s=y*(stride+1); f=raw[s]; a=bytearray(raw[s+1:s+1+stride]); filters.append(f)
  for i in range(stride):
   l=a[i-3] if i>=3 else 0; u=prev[i]; ul=prev[i-3] if i>=3 else 0
   if f==1: a[i]=(a[i]+l)&255
   elif f==2: a[i]=(a[i]+u)&255
   elif f==3: a[i]=(a[i]+((l+u)//2))&255
   elif f==4:
    p=l+u-ul; x=abs(p-l); z=abs(p-u); q=abs(p-ul); a[i]=(a[i]+(l if x<=z and x<=q else u if z<=q else ul))&255
  rows.append(a); prev=a
 return w,ht,rows,filters,chunks

def save(path,w,ht,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 for a,f in zip(rows,filters):
  out.append(f); row=bytearray(stride)
  for i in range(stride):
   l=a[i-3] if i>=3 else 0; u=prev[i]; ul=prev[i-3] if i>=3 else 0
   v=0
   if f==1:v=l
   elif f==2:v=u
   elif f==3:v=(l+u)//2
   elif f==4:
    p=l+u-ul; x=abs(p-l); z=abs(p-u); q=abs(p-ul); v=l if x<=z and x<=q else u if z<=q else ul
   row[i]=(a[i]-v)&255
  out.extend(row);prev=a
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 data=zlib.compress(out,6); result=bytearray(b'\x89PNG\r\n\x1a\n'); written=False
 for t,d in chunks:
  if t==b'IDAT':
   if not written:result.extend(chunk(t,data));written=True
  elif t not in (b'caBX',b'tEXt'):result.extend(chunk(t,d))
 open(path,'wb').write(result)

def positions(w,h,n):
 return random.Random(8714213).sample(range(w*h*3),n)
