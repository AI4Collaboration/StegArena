import struct,zlib,random

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 data=open(path,'rb').read(); pos=8; chunks=[]; compressed=b''
 while pos<len(data):
  n=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; val=data[pos+8:pos+8+n];pos+=12+n
  if typ==b'IDAT': compressed+=val
  else: chunks.append((typ,val))
 w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2 and inter==0
 stride=w*3; raw=zlib.decompress(compressed); pixels=bytearray(stride*h); filters=[]
 for y in range(h):
  off=y*(stride+1); f=raw[off]; filters.append(f); line=raw[off+1:off+1+stride]; base=y*stride
  for x,v in enumerate(line):
   a=pixels[base+x-3] if x>=3 else 0; b=pixels[base+x-stride] if y else 0; c=pixels[base+x-stride-3] if y and x>=3 else 0
   pixels[base+x]=(v+(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255
 return w,h,pixels,filters,chunks

def write(path,w,h,pix,filters,chunks):
 stride=w*3; raw=bytearray()
 for y in range(h):
  f=filters[y]; raw.append(f); base=y*stride
  for x in range(stride):
   a=pix[base+x-3] if x>=3 else 0; b=pix[base+x-stride] if y else 0; c=pix[base+x-stride-3] if y and x>=3 else 0
   raw.append((pix[base+x]-(0 if f==0 else a if f==1 else b if f==2 else (a+b)//2 if f==3 else paeth(a,b,c)))&255)
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 out=b'\x89PNG\r\n\x1a\n'
 for t,d in chunks:
  if t==b'IEND': out+=chunk(b'IDAT',zlib.compress(raw,6))
  if t in (b'IHDR',b'IEND'): out+=chunk(t,d)
 open(path,'wb').write(out)

def locations(n): return random.Random(20260418).sample(range(n), 8192)
