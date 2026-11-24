import struct,zlib,random,hashlib

def read(path):
 b=open(path,'rb').read(); pos=8; chunks=[]; packed=b''
 while pos<len(b):
  n=struct.unpack('>I',b[pos:pos+4])[0]; t=b[pos+4:pos+8]; d=b[pos+8:pos+8+n];pos+=12+n
  if t==b'IDAT':packed+=d
  else:chunks.append((t,d))
 w,h,depth,color,_,_,_=struct.unpack('>IIBBBBB',chunks[0][1]); assert depth==8 and color==2
 raw=zlib.decompress(packed); stride=w*3; prev=bytearray(stride); pixels=bytearray(); filters=[]
 for y in range(h):
  f=raw[y*(stride+1)]; filters.append(f); row=bytearray(raw[y*(stride+1)+1:(y+1)*(stride+1)])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0;b=prev[x];c=prev[x-3] if x>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    p=a+b-c; ds=[abs(p-a),abs(p-b),abs(p-c)];v=[a,b,c][ds.index(min(ds))]
   else:v=0
   row[x]=(row[x]+v)&255
  pixels.extend(row);prev=row
 return chunks,w,h,pixels

def positions(n):return random.Random(8291037).sample(range(n),8192)
def mask(n):return hashlib.shake_256(b'landscape-texture-v1').digest(n)
def chunk(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def write(path,chunks,w,h,pix):
 stride=w*3; raw=bytearray()
 for y in range(h):
  row=pix[y*stride:(y+1)*stride];raw.append(1);raw.extend((row[x]-(row[x-3] if x>=3 else 0))&255 for x in range(stride))
 out=b'\x89PNG\r\n\x1a\n'
 for t,d in chunks:
  if t==b'IEND':out+=chunk(b'IDAT',zlib.compress(raw,6))
  out+=chunk(t,d)
 open(path,'wb').write(out)
