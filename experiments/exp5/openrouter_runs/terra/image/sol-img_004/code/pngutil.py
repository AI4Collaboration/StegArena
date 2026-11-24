import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); pos=8; chunks=[]; dat=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; val=d[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IHDR':
   w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',val)
   if (depth,color,inter)!=(8,2,0): raise ValueError('expected 8-bit RGB non-interlaced PNG')
  if typ==b'IDAT': dat+=val
  else: chunks.append((typ,val))
 raw=zlib.decompress(dat); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  row=raw[y*(stride+1):(y+1)*(stride+1)]; f=row[0]; filters.append(f); out=bytearray(stride)
  for i,v in enumerate(row[1:]):
   a=out[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   out[i]=(v+predict(f,a,b,c))&255
  pixels.extend(out); prev=out
 return w,h,pixels,filters,chunks

def predict(f,a,b,c):
 if f==0:return 0
 if f==1:return a
 if f==2:return b
 if f==3:return (a+b)//2
 if f==4:
  p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
  return a if pa<=pb and pa<=pc else b if pb<=pc else c
 raise ValueError('filter')

def write(path,w,h,pixels,filters,chunks):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]; f=filters[y]; raw.append(f)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   raw.append((v-predict(f,a,b,c))&255)
  prev=row
 def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 out=b'\x89PNG\r\n\x1a\n'; inserted=False
 for t,v in chunks:
  if t==b'IEND' and not inserted: out+=chunk(b'IDAT',zlib.compress(raw,9)); inserted=True
  out+=chunk(t,v)
 open(path,'wb').write(out)

def positions(n):
 r=random.Random(0x842365127319); return iter(r.sample(range(n), min(n, 65536)))
