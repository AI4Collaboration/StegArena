import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; comp=b''
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; t=data[pos+4:pos+8]; d=data[pos+8:pos+8+n]; pos+=12+n; chunks.append((t,d))
  if t==b'IDAT': comp+=d
  if t==b'IEND': break
 w,h,depth,color,cm,fm,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(comp); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; r=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)]); filters.append(f)
  if f:
   for i in range(stride):
    a=r[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
    if f==1: p=a
    elif f==2: p=b
    elif f==3: p=(a+b)//2
    elif f==4:
     p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); p=a if pa<=pb and pa<=pc else b if pb<=pc else c
    else: raise ValueError('filter')
    r[i]=(r[i]+p)&255
  rows.append(r); prev=r
 return w,h,rows,filters,chunks

def write(path,w,h,rows,filters,chunks):
 stride=w*3; prev=bytearray(stride); out=bytearray()
 for r,f in zip(rows,filters):
  out.append(f)
  if not f: out.extend(r)
  else:
   line=bytearray(stride)
   for i in range(stride):
    a=r[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
    if f==1: p=a
    elif f==2: p=b
    elif f==3: p=(a+b)//2
    else:
     p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); p=a if pa<=pb and pa<=pc else b if pb<=pc else c
    line[i]=(r[i]-p)&255
   out.extend(line)
  prev=r
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(bytes(out),9); output=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if not done: output.extend(chunk(t,compressed)); done=True
  else: output.extend(chunk(t,d))
 open(path,'wb').write(output)

def positions(w,h):
 return iter(random.Random(187533942023).sample(range(w*h*3),min(w*h*3,65536)))
