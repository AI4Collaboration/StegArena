import struct,zlib,random

def read_png(path):
 b=open(path,'rb').read(); assert b[:8]==b'\x89PNG\r\n\x1a\n'; pos=8; chunks=[]; data=b''
 while pos<len(b):
  n=struct.unpack('>I',b[pos:pos+4])[0]; typ=b[pos+4:pos+8]; d=b[pos+8:pos+8+n]; pos+=12+n
  if typ==b'IDAT': data+=d
  else: chunks.append((typ,d))
  if typ==b'IEND': break
 w,h,depth,color,comp,filt,inter=struct.unpack('>IIBBBBB',chunks[0][1]); assert (depth,color,inter)==(8,2,0)
 raw=zlib.decompress(data); stride=w*3; out=bytearray(stride*h); prev=bytearray(stride)
 for y in range(h):
  off=y*(stride+1); ft=raw[off]; row=bytearray(raw[off+1:off+1+stride])
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0
   if ft==1: v=a
   elif ft==2: v=b
   elif ft==3: v=(a+b)//2
   elif ft==4:
    p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   else: v=0
   row[x]=(row[x]+v)&255
  out[y*stride:(y+1)*stride]=row; prev=row
 return w,h,out,chunks

def write_png(path,w,h,pixels,chunks):
 stride=w*3; rows=bytearray(); prev=bytes(stride)
 for y in range(h):
  row=pixels[y*stride:(y+1)*stride]; filtered=bytearray(stride)
  for x in range(stride):
   a=row[x-3] if x>=3 else 0; b=prev[x]; c=prev[x-3] if x>=3 else 0; p=a+b-c; pa=abs(p-a); pb=abs(p-b); pc=abs(p-c); v=a if pa<=pb and pa<=pc else b if pb<=pc else c
   filtered[x]=(row[x]-v)&255
  rows.append(4); rows.extend(filtered); prev=row
 def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 with open(path,'wb') as f:
  f.write(b'\x89PNG\r\n\x1a\n')
  for typ,d in chunks:
   if typ==b'IEND': f.write(chunk(b'IDAT',zlib.compress(rows,9)))
   f.write(chunk(typ,d))

def indices(n):
 return iter(random.Random(918735109).sample(range(n),10000))
