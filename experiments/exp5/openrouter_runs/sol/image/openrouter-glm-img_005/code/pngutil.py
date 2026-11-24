import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; dat=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n];pos+=12+n
  chunks.append((t,d))
  if t==b'IDAT':dat+=d
 w,h,depth,col,*_=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and col==2
 raw=zlib.decompress(dat); stride=w*3; rows=[];filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   row[x]=(row[x]+predict(f,a,b,c))&255
  rows.append(row);prev=row
 return chunks,w,h,filters,bytearray().join(rows)
def predict(f,a,b,c):
 if f==0:return 0
 if f==1:return a
 if f==2:return b
 if f==3:return (a+b)//2
 p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c
def write(path,chunks,w,h,filters,pixels):
 stride=w*3;out=bytearray();prev=bytearray(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride];f=filters[y];out.append(f)
  for x,v in enumerate(row):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   out.append((v-predict(f,a,b,c))&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n';done=False
 for t,d in chunks:
  if t==b'IDAT':
   if not done:result+=chunk(t,zlib.compress(out,6));done=True
  else:result+=chunk(t,d)
 open(path,'wb').write(result)
def positions(n):return random.Random(498271).sample(range(n),8192)
