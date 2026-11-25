import struct,zlib,random

def load(path):
 p=open(path,'rb').read(); assert p[:8]==b'\x89PNG\r\n\x1a\n'; i=8; chunks=[]; data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0]; typ=p[i+4:i+8]; v=p[i+8:i+8+n]; i+=n+12
  if typ==b'IDAT': data+=v
  else: chunks.append((typ,v))
  if typ==b'IEND': break
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 return w,h,chunks,bytearray(zlib.decompress(data))

def paeth(a,b,c):
 p=a+b-c; x=abs(p-a); y=abs(p-b); z=abs(p-c)
 return a if x<=y and x<=z else b if y<=z else c

def unfilter(raw,prev,t):
 out=bytearray(len(raw))
 for i,v in enumerate(raw):
  a=out[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
  q=0 if t==0 else a if t==1 else b if t==2 else (a+b)//2 if t==3 else paeth(a,b,c)
  out[i]=(v+q)&255
 return out

def filterrow(row,prev,t):
 out=bytearray(len(row))
 for i,v in enumerate(row):
  a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
  q=0 if t==0 else a if t==1 else b if t==2 else (a+b)//2 if t==3 else paeth(a,b,c)
  out[i]=(v-q)&255
 return out

def positions(w,h,n): return random.Random(29341255019).sample(range(w*h*3),n)
def chunk(t,v): return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
def save(path,chunks,raw):
 p=b'\x89PNG\r\n\x1a\n'; d=zlib.compress(raw,6)
 for t,v in chunks:
  if t==b'IEND':
   for i in range(0,len(d),65536): p+=chunk(b'IDAT',d[i:i+65536])
  p+=chunk(t,v)
 open(path,'wb').write(p)
