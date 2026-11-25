import struct,zlib,random

def read(path):
 b=open(path,'rb').read(); p=8; chunks=[]; dat=b''
 while p<len(b):
  n=struct.unpack('>I',b[p:p+4])[0]; t=b[p+4:p+8]; d=b[p+8:p+8+n]; p+=12+n
  chunks.append((t,d))
  if t==b'IDAT': dat+=d
 w,h,depth,col,_,_,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and col==2 and inter==0
 raw=zlib.decompress(dat); stride=w*3; pix=bytearray(); filters=[]; prev=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=raw[start]; filters.append(f); row=bytearray(raw[start+1:start+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    q=a+b-c; da=abs(q-a);db=abs(q-b);dc=abs(q-c); v=a if da<=db and da<=dc else b if db<=dc else c
   else: v=0
   row[x]=(row[x]+v)&255
  pix.extend(row); prev=row
 return w,h,pix,filters,chunks

def write(path,w,h,pix,filters,chunks):
 stride=w*3; raw=bytearray();prev=bytearray(stride)
 for y in range(h):
  row=pix[y*stride:(y+1)*stride]; f=filters[y];raw.append(f)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    q=a+b-c;da=abs(q-a);db=abs(q-b);dc=abs(q-c);v=a if da<=db and da<=dc else b if db<=dc else c
   else:v=0
   raw.append((row[x]-v)&255)
  prev=row
 dat=zlib.compress(raw,6); out=bytearray(b'\x89PNG\r\n\x1a\n'); done=False
 for t,d in chunks:
  if t==b'IDAT':
   if done:continue
   d=dat;done=True
  out+=struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 open(path,'wb').write(out)

def positions(n):
 r=random.Random(789340123); return r.sample(range(n), min(n,65536))
