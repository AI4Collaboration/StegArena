import struct,zlib

def load(path):
 p=open(path,'rb').read(); pos=8; compressed=b''
 while pos<len(p):
  n=struct.unpack('>I',p[pos:pos+4])[0]; t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n]; pos+=n+12
  if t==b'IHDR': header=d
  if t==b'IDAT': compressed+=d
 w,h,depth,color,_,_,inter=struct.unpack('>IIBBBBB',header)
 assert depth==8 and color==2 and inter==0
 raw=zlib.decompress(compressed); stride=w*3; out=bytearray(); prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); f=raw[off]; row=bytearray(raw[off+1:off+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[x]=(row[x]+v)&255
  out.extend(row); prev=row
 return header,out

def save(path,header,pixels):
 w,h,*_=struct.unpack('>IIBBBBB',header); stride=w*3
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 raw=bytearray(); prev=bytearray(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]
  candidates=[]
  for f in (0,1,2,3,4):
   result=bytearray(stride)
   for x,a0 in enumerate(row):
    a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
    if f==0: v=0
    elif f==1: v=a
    elif f==2: v=b
    elif f==3: v=(a+b)//2
    else:
     p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
    result[x]=(a0-v)&255
   candidates.append((sum(min(v,256-v) for v in result),f,result))
  _,f,result=min(candidates); raw.append(f); raw.extend(result); prev=row
 open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
