import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; chunks=[]; pos=8
 while pos<len(p):
  n=struct.unpack_from('>I',p,pos)[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; chunks.append((t,d)); pos+=n+12
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; a=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)]); filters.append(f)
  for i in range(stride):
   l=a[i-3] if i>=3 else 0; u=prev[i]; ul=prev[i-3] if i>=3 else 0
   if f==1: v=l
   elif f==2: v=u
   elif f==3: v=(l+u)//2
   elif f==4:
    q=l+u-ul; x=abs(q-l); z=abs(q-u); k=abs(q-ul); v=l if x<=z and x<=k else u if z<=k else ul
   else: v=0
   a[i]=(a[i]+v)&255
  rows.append(a); prev=a
 return chunks,rows,filters

def write(path,chunks,rows,filters):
 stride=len(rows[0]); prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f); a=bytearray(stride)
  for i in range(stride):
   l=row[i-3] if i>=3 else 0; u=prev[i]; ul=prev[i-3] if i>=3 else 0
   if f==1: v=l
   elif f==2: v=u
   elif f==3: v=(l+u)//2
   elif f==4:
    q=l+u-ul; x=abs(q-l); z=abs(q-u); k=abs(q-ul); v=l if x<=z and x<=k else u if z<=k else ul
   else: v=0
   a[i]=(row[i]-v)&255
  raw.extend(a); prev=row
 data=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   d=data; done=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(rows):
 n=len(rows)*len(rows[0]); r=random.Random(123456789); return iter(r.sample(range(n), min(n, 65536)))
