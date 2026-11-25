import struct,zlib
filters=[]

def load(path):
 p=open(path,'rb').read();i=8;data=b''
 while i<len(p):
  n=struct.unpack('>I',p[i:i+4])[0];t=p[i+4:i+8];v=p[i+8:i+8+n];i+=n+12
  if t==b'IHDR': hdr=v
  if t==b'IDAT': data+=v
 w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',hdr);assert depth==8 and col==2 and inter==0
 raw=zlib.decompress(data);stride=w*3;out=bytearray();prev=bytearray(stride);pos=0
 for y in range(h):
  f=raw[pos];filters.append(f);pos+=1;row=bytearray(raw[pos:pos+stride]);pos+=stride
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  out+=row;prev=row
 return hdr,out

def save(path,hdr,data):
 w,h,*_=struct.unpack('>IIBBBBB',hdr);stride=w*3
 def chunk(t,v):return struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 rows=[]
 for y in range(h):
  row=data[y*stride:(y+1)*stride];prev=data[(y-1)*stride:y*stride] if y else bytes(stride);filtered=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   q=a+b-c;pa=abs(q-a);pb=abs(q-b);pc=abs(q-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   f=filters[y]
   if f==0:v=0
   elif f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   filtered[x]=(row[x]-v)&255
  rows.append(bytes([filters[y]])+filtered)
 raw=b''.join(rows)
 compressed=zlib.compress(raw,6)
 open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',hdr)+b''.join(chunk(b'IDAT',compressed[i:i+65536]) for i in range(0,len(compressed),65536))+chunk(b'IEND',b''))
