import struct,zlib

def read(path):
 b=open(path,'rb').read(); p=8; chunks=[]; data=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n];p+=n+12
  chunks.append((t,d))
  if t==b'IDAT':data+=d
 w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and inter==0
 channels={2:3,6:4}[color]; stride=w*channels; raw=zlib.decompress(data); rows=[];filters=[];prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; filters.append(f); row=bytearray(raw[pos+1:pos+1+stride])
  for x in range(stride):
   a=row[x-channels] if x>=channels else 0;b=prev[x];c=prev[x-channels] if x>=channels else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   row[x]=(row[x]+v)&255
  rows.append(row);prev=row
 return chunks,rows,filters,channels

def write(path,chunks,rows,filters,ch):
 out=bytearray();prev=bytearray(len(rows[0]))
 for row,f in zip(rows,filters):
  out.append(f)
  for x,value in enumerate(row):
   a=row[x-ch] if x>=ch else 0;b=prev[x];c=prev[x-ch] if x>=ch else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:v=0
   out.append((value-v)&255)
  prev=row
 data=zlib.compress(out,6); result=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done:continue
   d=data;done=True
  result+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(result)
