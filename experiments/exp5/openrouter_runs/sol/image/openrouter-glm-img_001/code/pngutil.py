import struct,zlib

def read(path):
 p=open(path,'rb').read(); pos=8; chunks=[]; data=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=n+12
  if t==b'IDAT':data+=d
  else:chunks.append((t,d))
 w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and col==2 and inter==0
 raw=zlib.decompress(data); stride=w*3; out=bytearray(); prev=bytearray(stride); filters=[]
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c; pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out.extend(row); prev=row
 return out,w,h,chunks,filters

def write(path,out,w,h,chunks,filters):
 stride=w*3; raw=bytearray(); prev=bytearray(stride)
 for y,f in enumerate(filters):
  row=out[y*stride:(y+1)*stride]; raw.append(f)
  for x,value in enumerate(row):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   raw.append((value-v)&255)
  prev=row
 def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 result=b'\x89PNG\r\n\x1a\n'
 for t,d in chunks:
  if t==b'IEND':result+=chunk(b'IDAT',zlib.compress(raw,6))
  result+=chunk(t,d)
 open(path,'wb').write(result)
