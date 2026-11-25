import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'
 chunks=[]; i=8
 while i<len(b):
  n=int.from_bytes(b[i:i+4],'big'); t=b[i+4:i+8]; d=b[i+8:i+8+n]; chunks.append((t,d)); i+=n+12
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; filters.append(f); row=bytearray(raw[pos+1:pos+1+stride])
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
 return chunks,w,h,pixels,filters

def write(path,chunks,w,h,pixels,filters):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y,f in enumerate(filters):
  row=pixels[y*stride:(y+1)*stride]; raw.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: q=a
   elif f==2: q=b
   elif f==3: q=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); q=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: q=0
   raw.append((v-q)&255)
  prev=row
 data=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done: continue
   done=True
   for k in range(0,len(data),65536):
    part=data[k:k+65536]; out+=struct.pack('>I',len(part))+t+part+struct.pack('>I',zlib.crc32(t+part)&0xffffffff)
   continue
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def indices(n):
 r=random.Random(724320183); return iter(r.sample(range(n),8192))
