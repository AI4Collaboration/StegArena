import struct,zlib,random

def read(path):
 d=open(path,'rb').read(); assert d[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; compressed=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; typ=d[pos+4:pos+8]; val=d[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IDAT': compressed+=val
  else: chunks.append((typ,val))
  if typ==b'IEND': break
 hdr=chunks[0][1]; w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',hdr); assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(compressed); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride); idx=0
 for y in range(h):
  f=raw[idx]; filters.append(f); idx+=1; row=bytearray(raw[idx:idx+stride]); idx+=stride
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[x]=(row[x]+v)&255
  pixels.extend(row); prev=row
 return w,h,pixels,filters,chunks

def write(path,w,h,pixels,filters,chunks):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]; f=filters[y]; raw.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   raw.append((row[x]-v)&255)
  prev=row
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 comp=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n')
 for t,v in chunks:
  if t==b'IEND':
   for i in range(0,len(comp),65536): out+=chunk(b'IDAT',comp[i:i+65536])
  out+=chunk(t,v)
 open(path,'wb').write(out)

def positions(n,count): return random.Random(329704731).sample(range(n),count)
