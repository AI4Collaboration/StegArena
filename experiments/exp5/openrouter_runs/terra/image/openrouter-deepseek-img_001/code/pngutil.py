import struct,zlib

def paeth(a,b,c):
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; compressed=b''
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; v=data[pos+8:pos+8+n]; pos+=n+12
  chunks.append((typ,v))
  if typ==b'IDAT': compressed+=v
  if typ==b'IEND': break
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,comp,filt,inter)==(8,2,0,0,0)
 raw=zlib.decompress(compressed); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); row=bytearray(raw[off+1:off+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; row[x]=(row[x]+v)&255
  pixels.extend(row); prev=row
 return chunks,w,h,pixels,filters

def write(path,chunks,w,h,pixels,filters):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  f=filters[y]; raw.append(f); row=pixels[y*stride:(y+1)*stride]
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; raw.append((row[x]-v)&255)
  prev=row
 compressed=zlib.compress(raw,9); out=bytearray(b'\x89PNG\r\n\x1a\n'); inserted=False
 for typ,v in chunks:
  if typ==b'IDAT':
   if inserted: continue
   v=compressed; inserted=True
  out+=struct.pack('>I',len(v))+typ+v+struct.pack('>I',zlib.crc32(typ+v)&0xffffffff)
 open(path,'wb').write(out)
