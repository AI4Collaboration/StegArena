import struct,zlib

def load(path):
 p=open(path,'rb').read(); pos=8; compressed=b''; ihdr=None
 while pos<len(p):
  n=struct.unpack_from('>I',p,pos)[0]; typ=p[pos+4:pos+8]; data=p[pos+8:pos+8+n]; pos+=n+12
  if typ==b'IHDR': ihdr=data
  if typ==b'IDAT': compressed+=data
  if typ==b'IEND': break
 w,h,depth,color,comp,fil,inter=struct.unpack('>IIBBBBB',ihdr)
 assert (depth,color,comp,fil,inter)==(8,2,0,0,0)
 raw=zlib.decompress(compressed); stride=w*3; result=bytearray(stride*h); prev=bytearray(stride)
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
  result[y*stride:(y+1)*stride]=row; prev=row
 return w,h,result

def save(path,w,h,pixels):
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 stride=w*3; raw=b''.join(b'\0'+pixels[y*stride:(y+1)*stride] for y in range(h))
 open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
