import struct,zlib

def load(path):
 d=open(path,'rb').read(); p=8; chunks=[]; packed=b''
 while p<len(d):
  n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]; v=d[p+8:p+8+n]; p+=n+12
  chunks.append((t,v))
  if t==b'IHDR':
   w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',v)
  if t==b'IDAT': packed+=v
 assert depth==8 and inter==0
 bpp={2:3,6:4,0:1,4:2}[color]; stride=w*bpp; data=zlib.decompress(packed); rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  f=data[y*(stride+1)]; row=bytearray(data[y*(stride+1)+1:(y+1)*(stride+1)]); filters.append(f)
  for x in range(stride):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   row[x]=(row[x]+predict(f,a,b,c))&255
  rows.append(row); prev=row
 return chunks,rows,filters,bpp

def predict(f,a,b,c):
 if f==0:return 0
 if f==1:return a
 if f==2:return b
 if f==3:return (a+b)//2
 p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c)
 return a if pa<=pb and pa<=pc else b if pb<=pc else c

def save(path,chunks,rows,filters,bpp):
 raw=bytearray(); prev=bytearray(len(rows[0]))
 for row,f in zip(rows,filters):
  raw.append(f)
  for x,v in enumerate(row):
   a=row[x-bpp] if x>=bpp else 0; b=prev[x]; c=prev[x-bpp] if x>=bpp else 0
   raw.append((v-predict(f,a,b,c))&255)
  prev=row
 packed=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,v in chunks:
  if t==b'IDAT':
   if done:continue
   v=packed;done=True
  out+=struct.pack('>I',len(v))+t+v+struct.pack('>I',zlib.crc32(t+v)&0xffffffff)
 open(path,'wb').write(out)
