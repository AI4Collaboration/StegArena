import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
 pos=8; chunks=[]; compressed=b''
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IHDR': w,h,depth,color,_,_,interlace=struct.unpack('>IIBBBBB',val); assert depth==8 and color==2 and interlace==0
  if typ==b'IDAT': compressed+=val
  chunks.append((typ,val))
 raw=zlib.decompress(compressed); stride=w*3; pix=bytearray(stride*h); filters=[]
 def paeth(a,b,c):
  p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
  return a if x<=y and x<=z else b if y<=z else c
 for y in range(h):
  start=y*(stride+1); f=raw[start]; filters.append(f)
  for x in range(stride):
   a=pix[y*stride+x-3] if x>=3 else 0; b=pix[(y-1)*stride+x] if y else 0; c=pix[(y-1)*stride+x-3] if y and x>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; pix[y*stride+x]=(raw[start+1+x]+v)&255
 return w,h,pix,filters,chunks

def write(path,w,h,pix,filters,chunks):
 stride=w*3; raw=bytearray()
 def paeth(a,b,c):
  p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
  return a if x<=y and x<=z else b if y<=z else c
 for y in range(h):
  f=filters[y]; raw.append(f)
  for x in range(stride):
   a=pix[y*stride+x-3] if x>=3 else 0; b=pix[(y-1)*stride+x] if y else 0; c=pix[(y-1)*stride+x-3] if y and x>=3 else 0
   v=(0,a,b,(a+b)//2,paeth(a,b,c))[f]; raw.append((pix[y*stride+x]-v)&255)
 def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for typ,val in chunks:
  if typ==b'IDAT':
   if done: continue
   val=zlib.compress(raw,9); done=True
  out+=chunk(typ,val)
 open(path,'wb').write(out)

def positions(n):
 rng=random.Random(483963281); return rng.sample(range(n),100000)
