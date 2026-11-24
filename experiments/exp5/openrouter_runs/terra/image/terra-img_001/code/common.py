import struct,zlib,random

def read(path):
 data=open(path,'rb').read(); assert data[:8]==b'\x89PNG\r\n\x1a\n'
 chunks=[]; pos=8
 while pos<len(data):
  n=struct.unpack_from('>I',data,pos)[0]; typ=data[pos+4:pos+8]; payload=data[pos+8:pos+8+n];chunks.append((typ,payload));pos+=12+n
 w,h,depth,col,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]);assert (depth,col,comp,filt,inter)==(8,2,0,0,0)
 raw=zlib.decompress(b''.join(d for t,d in chunks if t==b'IDAT')); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); ft=raw[off]; filters.append(ft); row=bytearray(raw[off+1:off+1+stride])
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if ft==1: p=a
   elif ft==2:p=b
   elif ft==3:p=(a+b)//2
   elif ft==4:
    p=a+b-c; pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:p=0
   row[i]=(row[i]+p)&255
  rows.append(row);prev=row
 return chunks,w,h,rows,filters

def positions(w,h,n):
 return random.Random(183908451).sample(range(w*h*3),n)

def save(path,chunks,w,rows,filters):
 stride=w*3; prev=bytearray(stride); compressor=zlib.compressobj(6); compressed=[]
 for row,ft in zip(rows,filters):
  out=bytearray(stride+1);out[0]=ft
  for i in range(stride):
   a=row[i-3] if i>=3 else 0;b=prev[i];c=prev[i-3] if i>=3 else 0
   if ft==1:p=a
   elif ft==2:p=b
   elif ft==3:p=(a+b)//2
   elif ft==4:
    p=a+b-c;pa=abs(p-a);pb=abs(p-b);pc=abs(p-c);p=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else:p=0
   out[i+1]=(row[i]-p)&255
  compressed.append(compressor.compress(out));prev=row
 compressed.append(compressor.flush()); image=b''.join(compressed); out=bytearray(b'\x89PNG\r\n\x1a\n');done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done:continue
   d=image;done=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)
