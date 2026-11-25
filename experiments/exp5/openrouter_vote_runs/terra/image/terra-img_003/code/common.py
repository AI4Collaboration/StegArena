import struct,zlib,random

def read(path):
 p=open(path,'rb').read(); pos=8; data=b''
 while pos<len(p):
  n=int.from_bytes(p[pos:pos+4],'big'); t=p[pos+4:pos+8]; d=p[pos+8:pos+8+n];pos+=12+n
  if t==b'IHDR': w,h,depth,col,comp,fil,inter=struct.unpack('>IIBBBBB',d); assert (depth,col,inter)==(8,2,0)
  if t==b'IDAT': data+=d
 raw=zlib.decompress(data); stride=w*3; rows=[]; filters=[]; prev=bytearray(stride)
 for y in range(h):
  start=y*(stride+1); f=raw[start]; filters.append(f); row=bytearray(raw[start+1:start+1+stride])
  for i in range(stride):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1: v=a
   elif f==2: v=b
   elif f==3: v=(a+b)//2
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); v=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   else: v=0
   row[i]=(row[i]+v)&255
  rows.append(row);prev=row
 return w,h,rows,filters

def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
def write(path,w,h,rows,filters):
 stride=w*3; prev=bytearray(stride); raw=bytearray()
 for row,f in zip(rows,filters):
  raw.append(f)
  for i,x in enumerate(row):
   a=row[i-3] if i>=3 else 0; b=prev[i]; c=prev[i-3] if i>=3 else 0
   if f==1:v=a
   elif f==2:v=b
   elif f==3:v=(a+b)//2
   elif f==4:
    pp=a+b-c; pa=abs(pp-a); pb=abs(pp-b); pc=abs(pp-c); v=a if pa<=pb and pa<=pc else (b if pb<=pc else c)
   else:v=0
   raw.append((x-v)&255)
  prev=row
 d=zlib.compress(raw,6); out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
 for i in range(0,len(d),65536):out+=chunk(b'IDAT',d[i:i+65536])
 open(path,'wb').write(out+chunk(b'IEND',b''))
def positions(w,h):
 r=random.Random(97813531)
 return iter(r.sample(range(w*h*3), 65536))
