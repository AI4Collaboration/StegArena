import zlib,struct,random

def read(path):
 p=open(path,'rb').read(); off=8; chunks=[]; ds=[]
 while off<len(p):
  n=int.from_bytes(p[off:off+4],'big'); t=p[off+4:off+8]; d=p[off+8:off+8+n]; off+=n+12
  if t==b'IDAT': ds.append(d)
  else: chunks.append((t,d))
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(b''.join(ds)); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  pos=y*(stride+1); f=raw[pos]; filters.append(f); row=bytearray(raw[pos+1:pos+1+stride])
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[i]=(row[i]+v)&255
  rows.append(row); prev=row
 return w,h,rows,(chunks,filters)

def write(path,w,h,rows,info):
 chunks,filters=info; raw=bytearray(); prev=bytearray(w*3)
 for row,filt in zip(rows,filters):
  raw.append(filt)
  for i,v in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if filt==1: pred=a
   elif filt==2: pred=b
   elif filt==3: pred=(a+b)//2
   elif filt==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); pred=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: pred=0
   raw.append((v-pred)&255)
  prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 compressed=zlib.compress(raw,6)
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n'); f.write(chunk(*chunks[0]));
  for i in range(0,len(compressed),65536): f.write(chunk(b'IDAT',compressed[i:i+65536]))
  for t,d in chunks[1:]: f.write(chunk(t,d))

def positions(w,h,n): return random.Random(725581862).sample(range(w*h*3),n)
