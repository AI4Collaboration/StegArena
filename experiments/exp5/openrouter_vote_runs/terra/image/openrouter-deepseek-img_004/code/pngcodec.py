import struct,zlib,random

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a);y=abs(p-b);z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def read(path):
 d=open(path,'rb').read(); chunks=[]; i=8; compressed=b''
 while i<len(d):
  n=struct.unpack('>I',d[i:i+4])[0];typ=d[i+4:i+8]; val=d[i+8:i+8+n];i+=n+12
  chunks.append((typ,val))
  if typ==b'IDAT':compressed+=val
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 stride=w*3; raw=zlib.decompress(compressed); pix=bytearray(h*stride); filters=[]
 for y in range(h):
  f=raw[y*(stride+1)];filters.append(f); row=raw[y*(stride+1)+1:(y+1)*(stride+1)]; off=y*stride
  for x,v in enumerate(row):
   a=pix[off+x-3] if x>=3 else 0;b=pix[off+x-stride] if y else 0;c=pix[off+x-stride-3] if y and x>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f];pix[off+x]=(v+pred)&255
 return chunks,w,h,pix,filters

def write(path,chunks,w,h,pix,filters):
 stride=w*3;raw=bytearray()
 for y in range(h):
  f=filters[y];raw.append(f);off=y*stride
  for x in range(stride):
   a=pix[off+x-3] if x>=3 else 0;b=pix[off+x-stride] if y else 0;c=pix[off+x-stride-3] if y and x>=3 else 0
   pred=(0,a,b,(a+b)//2,paeth(a,b,c))[f];raw.append((pix[off+x]-pred)&255)
 data=zlib.compress(raw,9);out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for typ,val in chunks:
  if typ==b"caBX":continue
  if typ==b'IDAT':
   if done:continue
   val=data;done=True
  out+=struct.pack('>I',len(val))+typ+val+struct.pack('>I',zlib.crc32(typ+val)&0xffffffff)
 open(path,'wb').write(out)

def positions(n):return random.Random(20250522).sample(range(n),4096)
