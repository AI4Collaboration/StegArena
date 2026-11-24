import struct,zlib

def read(path):
 d=open(path,'rb').read(); pos=8; chunks=[]; packed=b''
 while pos<len(d):
  n=struct.unpack('>I',d[pos:pos+4])[0]; t=d[pos+4:pos+8]; v=d[pos+8:pos+8+n]; chunks.append((t,v));pos+=12+n
  if t==b'IDAT': packed+=v
 w,h,depth,color,*_=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2
 raw=zlib.decompress(packed); stride=w*3; pixels=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for i in range(stride):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[i]=(row[i]+v)&255
  pixels.extend(row);prev=row
 return chunks,w,h,pixels,filters

def write(path,chunks,w,h,pixels,filters):
 stride=w*3;prev=bytearray(stride);raw=bytearray()
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride];f=filters[y];raw.append(f)
  for i in range(stride):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   raw.append((row[i]-v)&255)
  prev=row
 packed=zlib.compress(raw,6);out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for t,v in chunks:
  if t==b'IDAT':
   if done:continue
   v=packed;done=True
  out.extend(struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff))
 open(path,'wb').write(out)
